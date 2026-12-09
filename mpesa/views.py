
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .utils import initiate_stk_push, query_stk_push
from .models import MpesaTransaction
from vendors.models import VendorPrice


def mpesa_home(request):
    return JsonResponse({
        'message': 'MajiLens M-Pesa integration is ready.'
    })


@csrf_exempt
def mpesa_callback(request):
    if request.method != 'POST':
        return JsonResponse({
            'error': 'POST request required'
        }, status=405)

    try:
        data = json.loads(request.body)
        callback_data = data['Body']['stkCallback']

        checkout_id = callback_data.get('CheckoutRequestID')
        result_code = callback_data.get('ResultCode')
        result_description = callback_data.get('ResultDesc', '')

        if not checkout_id or result_code is None:
            raise ValueError('Missing callback transaction details.')

        transaction = MpesaTransaction.objects.filter(
            checkout_request_id=checkout_id
        ).first()

        if not transaction:
            print("No matching M-Pesa transaction:", checkout_id)
            return JsonResponse({
                'ResultCode': 0,
                'ResultDesc': 'Accepted'
            })

        transaction.result_code = int(result_code)
        transaction.result_description = result_description

        if int(result_code) == 0:
            transaction.status = 'SUCCESS'

            metadata = callback_data.get(
                'CallbackMetadata', {}
            ).get('Item', [])

            for item in metadata:
                if item.get('Name') == 'MpesaReceiptNumber':
                    transaction.mpesa_receipt_number = item.get('Value')
        else:
            transaction.status = 'FAILED'

        transaction.save()

        print("M-Pesa transaction updated:", checkout_id)

        return JsonResponse({
            'ResultCode': 0,
            'ResultDesc': 'Accepted'
        })

    except (ValueError, KeyError, TypeError) as error:
        print("Invalid M-Pesa callback:", error)

        return JsonResponse({
            'ResultCode': 1,
            'ResultDesc': 'Invalid callback data'
        }, status=400)


@login_required
@require_POST
def initiate_payment(request):
    phone_number = request.POST.get('phone_number', '').strip()
    vendor_price_id = request.POST.get('vendor_price_id', '').strip()
    quantity = request.POST.get('quantity', '1').strip()

    if phone_number.startswith('0'):
        phone_number = '254' + phone_number[1:]

    if (
        not phone_number.isdigit()
        or len(phone_number) != 12
        or not phone_number.startswith('254')
    ):
        return JsonResponse({
            'error': 'Enter a valid Kenyan phone number.'
        }, status=400)

    try:
        quantity = int(quantity)
        if quantity < 1:
            raise ValueError
    except (ValueError, TypeError):
        return JsonResponse({
            'error': 'Enter a valid quantity.'
        }, status=400)

    try:
        vendor_price_id = int(vendor_price_id)
    except (ValueError, TypeError):
        return JsonResponse({
            'error': 'Select a valid water price.'
        }, status=400)

    vendor_price = get_object_or_404(
        VendorPrice,
        id=vendor_price_id,
        is_available=True,
        vendor__is_active=True
    )

    total_amount = vendor_price.price * quantity

    if total_amount != total_amount.to_integral_value():
        return JsonResponse({
            'error': 'The total payment must be a whole number of shillings.'
        }, status=400)

    try:
        account_reference = 'MajiLens'

        result = initiate_stk_push(
            phone_number=phone_number,
            amount=int(total_amount),
            account_reference=account_reference,
            transaction_desc='MajiLens water purchase'
        )

        response_code = result.get('ResponseCode')
        checkout_request_id = result.get('CheckoutRequestID')

        MpesaTransaction.objects.create(
            user=request.user,
            vendor_price=vendor_price,
            quantity=quantity,
            phone_number=phone_number,
            amount=total_amount,
            account_reference=account_reference,
            merchant_request_id=result.get('MerchantRequestID'),
            checkout_request_id=checkout_request_id,
            status=(
                'PENDING'
                if str(response_code) == '0'
                else 'FAILED'
            ),
            result_code=(
                int(response_code)
                if str(response_code).isdigit()
                else None
            ),
            result_description=result.get('ResponseDescription', '')
        )

        return JsonResponse(result)

    except Exception as error:
        return JsonResponse({
            'error': str(error)
        }, status=502)



@login_required
@require_GET
def check_latest_payment_status(request):
    checkout_request_id = request.GET.get(
        'checkout_request_id', ''
    ).strip()

    if not checkout_request_id:
        return JsonResponse({
            'error': 'Checkout request ID is required.'
        }, status=400)

    transaction = get_object_or_404(
        MpesaTransaction,
        user=request.user,
        checkout_request_id=checkout_request_id
    )

    if transaction.status != 'PENDING':
        return JsonResponse({
            'status': transaction.status,
            'amount': str(transaction.amount),
            'result_code': transaction.result_code,
            'message': transaction.result_description
        })

    try:
        result = query_stk_push(
            transaction.checkout_request_id
        )

        result_code = result.get('ResultCode')
        description = result.get(
            'ResultDesc',
            result.get('Message', '')
        )

        # Keep the transaction pending while Safaricom processes it.
        if (
            result.get('Pending')
            or 'under processing' in description.lower()
            or 'still processing' in description.lower()
        ):
            transaction.result_description = description
            transaction.save(update_fields=[
                'result_description',
                'updated_at'
            ])

            return JsonResponse({
                'status': 'PENDING',
                'amount': str(transaction.amount),
                'message': description
            })

        if result_code is None:
            return JsonResponse({
                'status': 'PENDING',
                'amount': str(transaction.amount),
                'message': description or
                'Waiting for Safaricom confirmation.'
            })

        result_code = int(result_code)

        transaction.result_code = result_code
        transaction.result_description = description
        transaction.status = (
            'SUCCESS' if result_code == 0 else 'FAILED'
        )

        transaction.save()

        return JsonResponse({
            'status': transaction.status,
            'amount': str(transaction.amount),
            'result_code': result_code,
            'message': description
        })

    except Exception as error:
        return JsonResponse({
            'status': transaction.status,
            'message': 'Could not retrieve payment status.',
            'error': str(error)
        }, status=502)


@login_required
def transaction_history(request):
    transactions = MpesaTransaction.objects.filter(
        user=request.user
    ).select_related(
        'vendor_price',
        'vendor_price__vendor'
    ).order_by('-created_at')

    return render(request, 'mpesa/transaction_history.html', {
        'transactions': transactions
    })


@login_required
def payment_receipt(request, transaction_id):
    transaction = get_object_or_404(
        MpesaTransaction.objects.select_related(
            'vendor_price',
            'vendor_price__vendor'
        ),
        id=transaction_id,
        user=request.user
    )

    return render(request, 'mpesa/payment_receipt.html', {
        'transaction': transaction
    })
