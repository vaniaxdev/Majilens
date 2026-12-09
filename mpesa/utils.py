
import requests
import os
import base64
from datetime import datetime


def get_access_token():
    consumer_key = os.getenv('MPESA_CONSUMER_KEY')
    consumer_secret = os.getenv('MPESA_CONSUMER_SECRET')

    if not consumer_key or not consumer_secret:
        raise ValueError("M-Pesa API credentials are missing.")

    api_url = (
        'https://sandbox.safaricom.co.ke/'
        'oauth/v1/generate?grant_type=client_credentials'
    )

    response = requests.get(
        api_url,
        auth=(consumer_key, consumer_secret),
        timeout=30
    )

    response.raise_for_status()
    return response.json()['access_token']


def generate_password():
    shortcode = os.getenv('MPESA_SHORTCODE')
    passkey = os.getenv('MPESA_PASSKEY')

    if not shortcode or not passkey:
        raise ValueError("M-Pesa shortcode or passkey is missing.")

    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    password_string = shortcode + passkey + timestamp

    password = base64.b64encode(
        password_string.encode()
    ).decode('utf-8')

    return password, timestamp


def initiate_stk_push(
    phone_number,
    amount,
    account_reference,
    transaction_desc
):
    access_token = get_access_token()
    password, timestamp = generate_password()

    shortcode = os.getenv('MPESA_SHORTCODE')
    callback_url = os.getenv('MPESA_CALLBACK_URL')

    if not callback_url or not callback_url.startswith('https://'):
        raise ValueError("A valid HTTPS M-Pesa callback URL is required.")

    api_url = (
        'https://sandbox.safaricom.co.ke/'
        'mpesa/stkpush/v1/processrequest'
    )

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    payload = {
        'BusinessShortCode': shortcode,
        'Password': password,
        'Timestamp': timestamp,
        'TransactionType': 'CustomerPayBillOnline',
        'Amount': amount,
        'PartyA': phone_number,
        'PartyB': shortcode,
        'PhoneNumber': phone_number,
        'CallBackURL': callback_url,
        'AccountReference': account_reference,
        'TransactionDesc': transaction_desc
    }

    response = requests.post(
        api_url,
        json=payload,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def query_stk_push(checkout_request_id):
    access_token = get_access_token()
    password, timestamp = generate_password()

    shortcode = os.getenv('MPESA_SHORTCODE')

    if not shortcode:
        raise ValueError("M-Pesa shortcode is missing.")

    api_url = (
        'https://sandbox.safaricom.co.ke/'
        'mpesa/stkpushquery/v1/query'
    )

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    payload = {
        'BusinessShortCode': shortcode,
        'Password': password,
        'Timestamp': timestamp,
        'CheckoutRequestID': checkout_request_id
    }

    response = requests.post(
        api_url,
        json=payload,
        headers=headers,
        timeout=30
    )

    result = response.json()

    if response.status_code != 200:
        if result.get('errorCode') == '500.001.1001':
            return {
                'Pending': True,
                'Message': 'Safaricom is still processing this transaction.'
            }

        raise RuntimeError(
            f"Daraja error {response.status_code}: {response.text}"
        )

    return result
