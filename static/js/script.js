// Staff Task Management System
// Common JavaScript functions

document.addEventListener("DOMContentLoaded", function () {

    console.log("Staff Task Management System loaded successfully.");

    // Delete confirmation
    const deleteButtons = document.querySelectorAll(".delete-btn");

    deleteButtons.forEach(function (button) {
        button.addEventListener("click", function (event) {

            const confirmed = confirm(
                "Are you sure you want to delete this item?"
            );

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

    // Automatically hide messages after 4 seconds
    const messages = document.querySelectorAll(".message");

    messages.forEach(function (message) {
        setTimeout(function () {
            message.style.display = "none";
        }, 4000);
    });

});