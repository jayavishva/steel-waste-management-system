
document.addEventListener("DOMContentLoaded", function () {

    // Login form - Enter key
    const form = document.getElementById("login-form");

    if (form) {
        form.addEventListener("keydown", function (e) {
            if (e.key === "Enter") {
                e.preventDefault();
                form.requestSubmit();
            }
        });
    }

    // Password toggle
    const password = document.getElementById("password");
    const togglePassword = document.getElementById("togglePassword");

    if (password && togglePassword) {

        const eyeIcon = togglePassword.querySelector("i");

        togglePassword.addEventListener("click", function () {

            if (password.type === "password") {
                password.type = "text";
                eyeIcon.classList.replace("fa-eye", "fa-eye-slash");
            } else {
                password.type = "password";
                eyeIcon.classList.replace("fa-eye-slash", "fa-eye");
            }

        });
    }

});

