
// ==============================
// MAJILENS - MAIN JAVASCRIPT
// ==============================

document.addEventListener("DOMContentLoaded", function () {

    // Automatically close Django alert messages
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {
        setTimeout(function () {
            const closeButton = alert.querySelector(".btn-close");

            if (closeButton) {
                closeButton.click();
            }
        }, 5000);
    });

    // Close mobile navbar after selecting a link
    const navbar = document.querySelector("#mainNavbar");

    if (navbar) {
        const navLinks = navbar.querySelectorAll(".nav-link, .btn");

        navLinks.forEach(function (link) {
            link.addEventListener("click", function () {
                if (window.innerWidth < 992) {
                    const collapse = bootstrap.Collapse.getInstance(navbar);

                    if (collapse) {
                        collapse.hide();
                    }
                }
            });
        });
    }

    // Back to Top Button
    const backToTop = document.querySelector("#backToTop");

    if (backToTop) {

        window.addEventListener("scroll", function () {
            if (window.scrollY > 300) {
                backToTop.style.display = "flex";
            } else {
                backToTop.style.display = "none";
            }
        });

        backToTop.addEventListener("click", function () {
            window.scrollTo({
                top: 0,
                behavior: "smooth"
            });
        });

    }

    // Show and hide password fields
    const passwordToggles = document.querySelectorAll(".toggle-password");

    passwordToggles.forEach(function (button) {
        button.addEventListener("click", function () {
            const targetId = button.getAttribute("data-target");
            const passwordInput = document.getElementById(targetId);

            if (!passwordInput) return;

            if (passwordInput.type === "password") {
                passwordInput.type = "text";
                button.textContent = "🙈";
                button.setAttribute("aria-label", "Hide password");
            } else {
                passwordInput.type = "password";
                button.textContent = "👁";
                button.setAttribute("aria-label", "Show password");
            }
        });
    });

});
