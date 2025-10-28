function fetchAndDisplayData(jsonPath, pdfPath) {
  fetch(jsonPath)
    .then(response => {
      if (!response.ok) {
        throw new Error(`HTTP error! Status: ${response.status}`);
      }
      return response.json();
    })
    .then(data => {
      window.originalData = data;

      // Populate company name in the header
      document.querySelector('.main-content-headline h4').textContent = data.name || 'Company Name';

      // Populate each form field using specific class selectors
      document.querySelector('.main-content-companyURL input').value = (data.website && data.website !== "None") ? data.website : "";
      document.querySelector('.main-content-solution input').value = data.solution || '';

      document.querySelector('.main-content-info-location input').value = formatLocation(data.locations || '');
      document.querySelector('.main-content-industry-focus input').value = capitalize(data.cb_industry || '');
      document.querySelector('.main-content-founded-year input').value = ''; // No founding year in data
      document.querySelector('.main-content-size-status input').value = data.team_number || data.number_of_founders || '';
      document.querySelector('.investment-status input').value = capitalize(data.funding_stage) || '';

      // Update PDF document section
      updateDocumentsSection(pdfPath, data);
    })
    .catch(error => {
      console.error("Error loading JSON data:", error);
    });
}

/**
* Formats location array into a string
* @param {Array} locations - Array of location strings
* @returns {string} - Formatted location string
*/
function formatLocation(locations) {
  if (!locations || !Array.isArray(locations) || locations.length === 0) {
    return '';
  }

  const cleaned = locations.filter(loc => loc && loc !== 'None');
  return cleaned.join(', ');
}

function capitalize(sentence) {
  if (!sentence) return '';
  return sentence.charAt(0).toUpperCase() + sentence.slice(1);
}

/**
* Updates the Business Model Documents section
* @param {string} pdfPath - Path to the pitch deck PDF
*/
function updateDocumentsSection(pdfPath, data) {
  const documentsContainer = document.querySelector('.upper');

  // Clear existing document entries
  const documentRows = documentsContainer.querySelectorAll('.row.mb-4');
  documentRows.forEach(row => {
    if (!row.classList.contains('headline')) {
      row.remove();
    }
  });

  // Add pitch deck if path is provided
  if (pdfPath) {
    const documentRow = document.createElement('div');
    documentRow.className = 'row mb-4 BMC mt-3';
    documentRow.innerHTML = `
          <div class="col-3">
              <img src="/static/images/document.png" alt="">
          </div>
          <div class="col-6">
              <p class="filename">Pitch Deck</p>
          </div>
          <div class="col-3">
              <a href="${pdfPath}" target="_blank">View</a>
          </div>
      `;
    documentsContainer.appendChild(documentRow);
  } else {
    // Show no documents message
    const noDocumentsRow = document.createElement('div');
    noDocumentsRow.className = 'row mb-4 mt-3';
    noDocumentsRow.innerHTML = `
          <div class="col-12 text-center">
              <p>No documents available</p>
          </div>
      `;
    documentsContainer.appendChild(noDocumentsRow);
  }

  // Add Business Model Canvas document
  // Create the container row
  const documentRow = document.createElement('div');
  documentRow.className = 'row mb-4 BMC mt-3';
  documentRow.style.cursor = 'pointer';

  // Attach click event to trigger download
  documentRow.addEventListener('click', () => {
    generateBusinessModelCanvasPDF(data, 'newtab'); // triggers download
  });

  // Build inner HTML (same as Pitch Deck style)
  documentRow.innerHTML = `
    <div class="col-3">
      <img src="/static/images/document.png" alt="Document">
    </div>
    <div class="col-6">
      <p class="filename">Business Model Canvas</p>
    </div>
    <div class="col-3">
      <a href="#" onclick="event.preventDefault();">${"View"}</a>
    </div>
  `;

  // Append it under the Business Model Documents section
  documentsContainer.appendChild(documentRow);
}

/**
* Gets JSON and PDF paths from Flask session or URL parameters
* @returns {Object} - Object containing paths
*/
function getPaths() {
  const jsonPath = (typeof jsonPathFromServer !== 'undefined' ? jsonPathFromServer : null);
  const pdfPath = (typeof pdfPathFromServer !== 'undefined' ? pdfPathFromServer : null);

  return {
    jsonPath: jsonPath,
    pdfPath: pdfPath
  };
}

// Initialize the function when the page loads
document.addEventListener('DOMContentLoaded', function () {
  const paths = getPaths();

  if (paths.jsonPath) {
    fetchAndDisplayData(paths.jsonPath, paths.pdfPath);
  } else {
    console.error('No JSON path found for feature profile.');
    // Show error message on page
    document.querySelector('.left-content').innerHTML = '<div class="alert alert-danger">Error: Could not load company data. Please try again later.</div>';
  }
});