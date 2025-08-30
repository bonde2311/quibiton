document.addEventListener("DOMContentLoaded", function () {
    const numGuestsInput = document.getElementById("num_guests");
    const dynamicGuestFieldsContainer = document.getElementById("dynamic-guest-fields");

    function generateGuestFields(numGuests) {
        dynamicGuestFieldsContainer.innerHTML = '';

        for (let i = 1; i <= numGuests; i++) {
            const guestNameDiv = document.createElement('div');
            guestNameDiv.classList.add('mb-3');
            guestNameDiv.innerHTML = `
                <label for="guest_name_${i}" class="form-label fw-bold">
                    Accompanying Visitor Name ${i}
                </label>
                <input type="text" id="guest_name_${i}" name="guest_name[]" class="form-control"
                       placeholder="Enter name of accompanying visitor ${i}"/>
            `;

            const guestMobileDiv = document.createElement('div');
            guestMobileDiv.classList.add('mb-3');
            guestMobileDiv.innerHTML = `
                <label for="guest_mobile_number_${i}" class="form-label fw-bold">
                    Accompanying Visitor Mobile Number ${i}
                </label>
                <input type="text" id="guest_mobile_number_${i}" name="guest_mobile_number[]" class="form-control"
                       placeholder="Enter mobile number of accompanying visitor ${i}"/>
            `;

            dynamicGuestFieldsContainer.appendChild(guestNameDiv);
            dynamicGuestFieldsContainer.appendChild(guestMobileDiv);
        }
    }

    // Prevent Enter key from submitting the form
    const form = document.querySelector("form.o_website_form");
    form.addEventListener("keydown", function (event) {
        const isEnter = event.key === "Enter";
        const isTextarea = event.target.tagName.toLowerCase() === "textarea";

        if (isEnter && !isTextarea) {
            event.preventDefault();
        }
    });

    // Generate guest fields on number change
    numGuestsInput.addEventListener('input', function () {
        const numGuests = parseInt(numGuestsInput.value) || 1;
        generateGuestFields(numGuests);
    });

    // Generate guest fields on page load
    generateGuestFields(parseInt(numGuestsInput.value) || 1);

    // Submit form ONLY when button is clicked
    const submitBtn = document.getElementById("submit_registration_btn");
    if (submitBtn) {
        submitBtn.addEventListener("click", function () {
            form.submit();
        });
    }
});
