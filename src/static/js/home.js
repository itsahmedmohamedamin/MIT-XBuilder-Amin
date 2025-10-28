// Declare modal instance variable in a broader scope
let globalChoiceModalInstance;

document.addEventListener('DOMContentLoaded', function () {
    const fileInput = document.getElementById('fileInput');
    const fileNameDisplay = document.getElementById('fileName');
    const form = document.querySelector('.sustainable-form'); // Ensure this selector is correct
    const urlInput = form.querySelector('input[name="url"]'); // Ensure this selector is correct

    // Initialize Bootstrap Modal instance
    const choiceModalElem = document.getElementById('choiceModal');
    if (choiceModalElem && typeof bootstrap !== 'undefined' && bootstrap.Modal) {
        globalChoiceModalInstance = new bootstrap.Modal(choiceModalElem);
    } else {
        console.error("Failed to create Bootstrap Modal instance. Check if Bootstrap JS is loaded and the modal HTML (id='choiceModal') exists.");
    }

    if (fileInput) {
        fileInput.addEventListener('change', function (event) {
            const file = event.target.files[0];
            if (file) {
                fileNameDisplay.textContent = `Uploaded: ${file.name}`;
            } else {
                fileNameDisplay.textContent = '';
            }
        });
    } else {
        console.error("File input with id 'fileInput' not found.");
    }

    const chooseFileBtnModal = document.getElementById('chooseFileBtnModal');
    const chooseUrlBtnModal = document.getElementById('chooseUrlBtnModal');

    if (chooseFileBtnModal && form && urlInput) {
        chooseFileBtnModal.addEventListener('click', function () {
            urlInput.value = ''; // Clear URL input
            if (globalChoiceModalInstance) globalChoiceModalInstance.hide();
            submitFormWithLoading(form);
        });
    } else {
        console.error("Modal 'Use Pitch Deck' button or form/urlInput not found for event listener setup.");
    }

    if (chooseUrlBtnModal && form && fileInput && fileNameDisplay) {
        chooseUrlBtnModal.addEventListener('click', function () {
            fileInput.value = ''; // Clear file input
            fileNameDisplay.textContent = ''; // Clear displayed file name
            if (globalChoiceModalInstance) globalChoiceModalInstance.hide();
            submitFormWithLoading(form);
        });
    } else {
        console.error("Modal 'Use URL' button or form/fileInput/fileNameDisplay not found for event listener setup.");
    }
});

function startLoading(submitButton) {
    if (!submitButton) {
        return;
    }
    const buttonLoader = submitButton.querySelector('.button-loader');

    if (buttonLoader) {
        buttonLoader.style.visibility = 'visible';
    } else {
        console.error("Button loader span (.button-loader) not found inside submit button!");
    }
    submitButton.disabled = true;
}

function submitFormWithLoading(formElement) {
    if (!formElement) {
        console.error("Form element not provided to submitFormWithLoading function.");
        return;
    }
    const submitButton = formElement.querySelector('.btn-run-analysis');
    if (submitButton) {
        startLoading(submitButton);
    } else {
        console.error("Submit button (.btn-run-analysis) not found within the form for submitFormWithLoading.");
    }
    formElement.submit(); // Directly submit the form
}

// This function is called by the form's onsubmit attribute
function validateForm() {
    const form = document.querySelector('.sustainable-form');
    const fileInput = document.getElementById('fileInput');
    const urlInput = form.querySelector('input[name="url"]'); // Ensure this is the correct URL input
    const submitButton = form.querySelector('.btn-run-analysis');

    if (!form || !fileInput || !urlInput || !submitButton) {
        alert("A form configuration error occurred. Please contact support.");
        return false; // Prevent submission due to config error
    }

    const hasFile = fileInput.files && fileInput.files.length > 0;
    const hasUrl = urlInput.value.trim() !== '';

    if (hasFile && hasUrl) {
        if (globalChoiceModalInstance) {
            globalChoiceModalInstance.show();
        } else {
            ;
            alert("You've provided both inputs; please use only one.");
        }
        return false; // IMPORTANT: Prevent form submission, let modal handle the choice
    }

    if (!hasFile && !hasUrl) {
        alert("Please provide either a Pitch Deck OR a URL.");
        return false; // Prevent form submission
    }

    // If we reach here, exactly one input is provided.
    if (submitButton) {
        startLoading(submitButton);
    }
    return true; // Allow form submission
}