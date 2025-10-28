// Hide the loader after a bit on initial page load
window.addEventListener('load', () => {
  setTimeout(() => {
    document.getElementById('page-loader').classList.add('hidden');
  }, 200); // 1 second
});

// Show loader on link clicks (with page reloads)
document.addEventListener('DOMContentLoaded', () => {
  const links = document.querySelectorAll('a[href]');
  links.forEach(link => {
    if (link.getAttribute('target') !== '_blank' && !link.href.startsWith('javascript:')) {
      link.addEventListener('click', e => {
        // Prevent if modifier keys are used (e.g., Ctrl+Click)
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        document.getElementById('page-loader').classList.remove('hidden');
        // Wait for a short duration to allow the loader to show
        setTimeout(() => {
          document.getElementById('page-loader').classList.add('hidden');
        }, 200); // Adjust this duration as needed
      });
    }
  });
});


// Shared utility functions and tooltip functionality

// Function to load explanations into tooltips
function loadExplanation(tooltipId, explanation) {
  const tooltipElement = document.getElementById(tooltipId);
  if (tooltipElement && explanation) {
    tooltipElement.textContent = explanation;
  } else if (tooltipElement) {
    tooltipElement.textContent = "No explanation available";
  }
}

// Function to initialize tooltip interactions
function initializeTooltips() {
  // Connect info icons to corresponding tooltips with improved interaction
  const infoIcons = document.querySelectorAll('.info-icon');
  infoIcons.forEach(icon => {
    icon.addEventListener('mouseenter', function () {
      const scoreType = this.getAttribute('data-score-type');
      const tooltipContainer = document.querySelector(`.tooltip-container[data-score-type="${scoreType}"]`);
      if (tooltipContainer) {
        const tooltip = tooltipContainer.querySelector('.custom-tooltip');
        if (tooltip) {
          // Calculate position for tooltip to appear near the icon
          const iconRect = this.getBoundingClientRect();
          tooltip.style.position = 'fixed';
          tooltip.style.left = `${iconRect.left}px`;
          tooltip.style.top = `${iconRect.top - tooltip.offsetHeight - 10}px`;
          tooltip.style.visibility = 'visible';
          tooltip.style.opacity = '1';
          tooltip.style.display = 'block';
        }
      }
    });

    icon.addEventListener('mouseleave', function () {
      setTimeout(() => {
        const scoreType = this.getAttribute('data-score-type');
        const tooltipContainer = document.querySelector(`.tooltip-container[data-score-type="${scoreType}"]`);
        if (tooltipContainer) {
          const tooltip = tooltipContainer.querySelector('.custom-tooltip');
          if (tooltip && !tooltip.matches(':hover')) {
            tooltip.style.visibility = 'hidden';
            tooltip.style.opacity = '0';
          }
        }
      }, 200); // Small delay to prevent flickering
    });
  });

  // Make sure tooltips also hide when mouse leaves the tooltip itself
  const tooltips = document.querySelectorAll('.custom-tooltip');
  tooltips.forEach(tooltip => {
    tooltip.addEventListener('mouseleave', function () {
      this.style.visibility = 'hidden';
      this.style.opacity = '0';
    });
  });
}

// Utility function to capitalize words (including hyphenated words)
function capitalizeWords(str) {
  if (!str) return null;
  return str.replace(/\b\w+(-\w+)*\b/g, (txt) => {
    // Capitalize each part of a hyphenated word
    return txt
      .split('-')
      .map((word) => word.charAt(0).toUpperCase() + word.substr(1).toLowerCase())
      .join('-');
  });
}

window.generateBusinessModelCanvasPDF = function(data, returnType = 'download') {
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF('landscape');

  const splitText = (text, maxWidth) => doc.splitTextToSize(text, maxWidth);
  const pageW = doc.internal.pageSize.getWidth();
  const pageH = doc.internal.pageSize.getHeight();
  const hMargin = 10;
  const vMargin = 15;
  const titleHeight = 10;
  const gridY = vMargin + titleHeight;
  const gridH = pageH - gridY - vMargin;
  const boxWidth = (pageW - 2 * hMargin) / 5;
  const bottomBoxHeight = 40;
  const topBoxHeight = (gridH - bottomBoxHeight) / 2;
  const fullBottomWidth = (pageW - 2 * hMargin) / 2;

  const canvasTitle = data.name ? `${data.name} - Business Model Canvas` : 'Business Model Canvas';
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(16);
  doc.text(canvasTitle, pageW / 2, vMargin, { align: 'center' });

  const sections = {
    'Key Partners':           [hMargin, gridY, boxWidth, topBoxHeight * 2, 'key_partners'],
    'Key Activities':         [hMargin + boxWidth, gridY, boxWidth, topBoxHeight, 'key_activities'],
    'Key Resources':          [hMargin + boxWidth, gridY + topBoxHeight, boxWidth, topBoxHeight, 'key_resources'],
    'Value Propositions':     [hMargin + 2 * boxWidth, gridY, boxWidth, topBoxHeight * 2, 'value_propositions'],
    'Customer Relationships': [hMargin + 3 * boxWidth, gridY, boxWidth, topBoxHeight, 'customer_relationships'],
    'Channels':               [hMargin + 3 * boxWidth, gridY + topBoxHeight, boxWidth, topBoxHeight, 'channels'],
    'Customer Segments':      [hMargin + 4 * boxWidth, gridY, boxWidth, topBoxHeight * 2, 'customer_segments'],
    'Cost Structure':         [hMargin, gridY + topBoxHeight * 2, fullBottomWidth, bottomBoxHeight, 'cost_structure'],
    'Revenue Streams':        [hMargin + fullBottomWidth, gridY + topBoxHeight * 2, fullBottomWidth, bottomBoxHeight, 'revenue_streams'],
  };

  const lineHeight = 3.5;
  const bottomPadding = 1.5;

  Object.entries(sections).forEach(([title, [x, y, w, h, key]]) => {
    doc.setDrawColor(0);
    doc.rect(x, y, w, h);
    doc.setFont('helvetica', 'bold');
    doc.setFontSize(10);
    doc.text(title, x + 3, y + 5);

    doc.setFont('helvetica', 'normal');
    doc.setFontSize(8);
    let currentY = y + 10;
    const items = data[key] || [];
    const explanations = data[key + '_explanation'] || [];

    for (let i = 0; i < items.length; i++) {
      let fullText = `• ${items[i].trim()}`;
      if (explanations[i] && explanations[i].trim()) {
        fullText += ` (${explanations[i].trim()})`;
      }

      const lines = splitText(fullText, w - 8);
      const bulletHeight = (lines.length - 1) * lineHeight + 5;

      if (currentY + bulletHeight + bottomPadding > y + h) {
        if (currentY + lineHeight <= y + h) {
          doc.setFont('helvetica', 'italic');
          doc.setFontSize(7);
          doc.text('… (truncated)', x + 4, currentY);
        }
        break;
      }

      lines.forEach((line, idx) => {
        doc.setFont('helvetica', 'normal');
        doc.setFontSize(8);
        doc.text(line, x + 4, currentY);
        currentY += (idx === lines.length - 1) ? 5 : lineHeight;
      });
    }
  });

  const fileName = `${data.name || 'Company'}_Business_Model_Canvas.pdf`;

  if (returnType === 'bloburl') {
    const blob = doc.output('blob');
    const url = URL.createObjectURL(blob);
    return { url, fileName };
  } else if (returnType === 'blob') {
    return { blob: doc.output('blob'), fileName };
  } else if (returnType === 'newtab') {
    const blob = doc.output('blob');
    const url = URL.createObjectURL(blob);
    const newTab = window.open(url, '_blank');
    if (newTab) newTab.document.title = fileName
  }  
  else if (returnType === 'download') {
    doc.save(fileName);
  }
}
