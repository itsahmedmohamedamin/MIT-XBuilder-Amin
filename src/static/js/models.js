document.addEventListener('DOMContentLoaded', function () {
  const jsonPath = (typeof jsonPathFromServer !== 'undefined' ? jsonPathFromServer : null);

  fetch(jsonPath)
    .then(response => response.json())
    .then(data => {
      // Update headline with name
      document.getElementById('headline').innerText += ' for ' + data['name'] || '';

      // Update the HTML elements with data from the JSON
      document.getElementById('value-proposition').innerText = data['value_proposition'] || 'No Data Available';
      document.getElementById('value-creation').innerText = data['value_creation'] || 'No Data Available';
      document.getElementById('value-capture').innerText = data['value_capture'] || 'No Data Available';
      document.getElementById('revenue-model').innerText = data['revenue_model'] ? capitalizeWords(data['revenue_model']) : 'No Data Available';
      document.getElementById('sales-model').innerText = data['sales_model'].toUpperCase() || 'No Data Available';
      document.getElementById('st-gallen-business-model').innerText = capitalizeWords(data['st_gallen_business_model']) || 'No Data Available';
      document.getElementById('harvard-business-model').innerText = capitalizeWords(data['harvard_business_model']) || 'No Data Available';
      // document.getElementById('sustainable-business-model').innerText = capitalizeWords(data['sustainable_business_model']) || 'No Data Available';
      document.getElementById('archetype').innerText = capitalizeWords(data['archetype']) || 'No Data Available';

      // Update type and description for Gartner Hype Cycle
      document.getElementById('type').innerText = data['hype_cycle']['type_cycle'] ? capitalizeWords(data['hype_cycle']['type_cycle']) : 'No Type Available';
      document.getElementById('description').innerText = data['hype_cycle']['description'] || 'No Description Available';

      // Update image sources from JSON
      document.getElementById('graph-image').src = data['hype_cycle']['graph_image'] || '';
      document.getElementById('type-image').src = data['hype_cycle']['type_image'] || '';

      // Load explanations for business model tooltips using shared function
      loadExplanation('tooltip-revenue-model', data.revenue_model_explanation);
      loadExplanation('tooltip-sales-model', data.sales_model_explanation);
      loadExplanation('tooltip-archetype', data.archetype_explanation);
      loadExplanation('tooltip-harvard-business-model', data.harvard_business_model_explanation);
      loadExplanation('tooltip-st-gallen-business-model', data.st_gallen_business_model_explanation);
      loadExplanation('tooltip-sustainable-business-model', data.sustainable_business_model_explanation);
      loadExplanation('tooltip-hype-cycle', data.product_hype_cycle_category_explanation);

      // Initialize tooltips using shared function
      initializeTooltips();
    })
    .catch(error => console.error('Error fetching JSON:', error));
});

// Navigation function for business models page
function navigateToBusinessModels(type) {
  // Get the content text to match against business model panels
  let modelContent = '';

  if (type === 'archetype') {
    modelContent = document.getElementById('archetype').innerText;
    sessionStorage.setItem('triggerButton', 'toggle-archetypes');
  } else if (type === 'st-gallen') {
    modelContent = document.getElementById('st-gallen-business-model').innerText;
    sessionStorage.setItem('triggerButton', 'gallen-models');
  } else if (type === 'harvard') {
    modelContent = document.getElementById('harvard-business-model').innerText;
    sessionStorage.setItem('triggerButton', 'harvard-models');
  }

  // Store the model content for matching on the business models page
  if (modelContent && modelContent !== 'Loading...' && modelContent !== 'No Data Available') {
    sessionStorage.setItem('modelToClick', modelContent);
  }

  // Navigate to the business models page using relative URL
  window.location.href = '/business_models';
}