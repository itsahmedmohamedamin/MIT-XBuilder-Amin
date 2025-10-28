// Business Model Canvas JavaScript
let canvasData = {};

document.addEventListener('DOMContentLoaded', function () {
  initializeInteraction();

  if (typeof jsonPathFromServer !== 'undefined') {
    loadCanvasData();
  } else {
    console.error('JSON path not available');
    showErrorState();
  }
});

function initializeInteraction() {
  const grid = document.querySelector('.canvas-grid');
  const floatingBox = document.getElementById('floating-explanation');

  if (grid && floatingBox) {
    grid.addEventListener('mouseover', event => {
      if (event.target.tagName === 'LI' && event.target.dataset.explanation) {
        floatingBox.textContent = event.target.dataset.explanation;
        floatingBox.style.display = 'block';
      }
    });

    grid.addEventListener('mouseout', event => {
      if (event.target.tagName === 'LI') {
        floatingBox.style.display = 'none';
      }
    });

    grid.addEventListener('mousemove', event => {
      if (floatingBox.style.display === 'block') {
        // Position the floating box near the cursor
        floatingBox.style.left = `${event.clientX + 15}px`;
        floatingBox.style.top = `${event.clientY + 15}px`;
      }
    });
  }
}

async function loadCanvasData() {
  try {
    const response = await fetch(jsonPathFromServer);
    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

    const data = await response.json();
    canvasData = data;
    populateCanvas(data);

  } catch (error) {
    console.error('Error loading canvas data:', error);
    showErrorState();
  }
}

function populateCanvas(data) {
  const sections = [
    { id: 'key-partners', key: 'key_partners' },
    { id: 'key-activities', key: 'key_activities' },
    { id: 'key-resources', key: 'key_resources' },
    { id: 'value-propositions', key: 'value_propositions' },
    { id: 'customer-relationships', key: 'customer_relationships' },
    { id: 'channels', key: 'channels' },
    { id: 'customer-segments', key: 'customer_segments' },
    { id: 'cost-structure', key: 'cost_structure' },
    { id: 'revenue-streams', key: 'revenue_streams' }
  ];

  sections.forEach(section => {
    const listElement = document.getElementById(`${section.id}-list`);
    const items = data[section.key];
    const explanations = data[section.key + '_explanation'];

    if (items && Array.isArray(items) && items.length > 0) {
      listElement.innerHTML = '';
      items.forEach((item, index) => {
        if (item && item.trim()) {
          const listItem = document.createElement('li');
          listItem.textContent = item.trim();
          if (explanations && explanations[index] && explanations[index].trim()) {
            listItem.dataset.explanation = explanations[index].trim();
          }
          listElement.appendChild(listItem);
        }
      });
    } else {
      listElement.innerHTML = '<li class="loading">No data available</li>';
    }
  });
}

function showErrorState() {
  document.querySelectorAll('.canvas-list').forEach(list => {
    list.innerHTML = '<li class="loading">Error loading data</li>';
  });
}

function exportAsTxt() {
  let exportText = "BUSINESS MODEL CANVAS\n";
  exportText += "=".repeat(50) + "\n\n";

  const sections = [
    'Key Partners', 'Key Activities', 'Key Resources', 'Value Propositions',
    'Customer Relationships', 'Channels', 'Customer Segments',
    'Cost Structure', 'Revenue Streams'
  ];

  sections.forEach(title => {
    const key = title.toLowerCase().replace(/ /g, '_');
    const explanations = canvasData[key + '_explanation'] || [];
    exportText += `${title.toUpperCase()}:\n`;
    const items = canvasData[key];
    if (items && Array.isArray(items) && items.length > 0) {
      items.forEach((item, index) => {
        if (item && item.trim()) {
          let fullText = `• ${item.trim()}`;
          if (explanations[index] && explanations[index].trim()) {
            fullText += ` (${explanations[index].trim()})`;
          }
          exportText += fullText + '\n';
        }
      });
    } else {
      exportText += "• No data available\n";
    }
    exportText += "\n";
  });

  const blob = new Blob([exportText], { type: 'text/plain' });
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = canvasData['name'] + '_Business_Model_Canvas.txt';
  a.click();
  window.URL.revokeObjectURL(url);
}


function exportAsPdf() {
  generateBusinessModelCanvasPDF(canvasData); // defaults to download
}