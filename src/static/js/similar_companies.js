document.addEventListener('DOMContentLoaded', function () {
  // Get both JSON paths from window variables set in the template
  const dendroApiPath = "/api/dendrogram";
  const jsonPath = window.jsonPath;

  // Tooltip hover logic
  let tooltipHideTimeout = null;

  // Update the tooltip element creation to allow pointer events
  let tooltip = document.getElementById('dendro-tooltip');
  if (!tooltip) {
    tooltip = document.createElement('div');
    tooltip.id = 'dendro-tooltip';
    tooltip.style.position = 'absolute';
    tooltip.style.display = 'none';
    tooltip.style.background = '#fff';
    tooltip.style.border = '1px solid #ccc';
    tooltip.style.padding = '8px';
    tooltip.style.borderRadius = '4px';
    tooltip.style.boxShadow = '0 2px 8px rgba(0,0,0,0.15)';
    tooltip.style.zIndex = 10;
    tooltip.style.pointerEvents = 'auto'; // Allow pointer events
    document.body.appendChild(tooltip);
  } else {
    tooltip.style.pointerEvents = 'auto';
  }

  // Add tooltip mouse events to keep it open when hovered
  tooltip.addEventListener('mouseenter', () => {
    clearTimeout(tooltipHideTimeout);
    tooltip.style.display = 'block';
  });
  tooltip.addEventListener('mouseleave', () => {
    tooltipHideTimeout = setTimeout(() => {
      tooltip.style.display = 'none';
    }, 100);
  });

  // Features available for filtering
  const availableFeatures = [
    { key: "sales_model", label: "Sales Model" },
    { key: "funding_stage", label: "Funding Stage" },
    { key: "num_employees_enum", label: "Number of Employees" },
    { key: "short_description", label: "Short Description" },
    { key: "revenue_model", label: "Revenue Model" },
    { key: "industry_type", label: "Industry Type" }
  ];

  function dendroFeatureLabel(key) {
  if (key === "num_employees_enum") return "num employees";
  return key.replace(/_/g, " ");
  }

  // Function to fetch the dendrogram data with selected features
  const fetchDendrogramData = async () => {
    try {
      const selectedFeatures = getSelectedFeatures();
      const topNInput = document.getElementById('top-n-input');
      const topN = topNInput && topNInput.value ? topNInput.value : 2;
      let url = dendroApiPath + "?features=" + encodeURIComponent(selectedFeatures.join(","));
      url += "&top_n=" + encodeURIComponent(topN);

      const response = await fetch(url);
      const data = await response.json();

      // Clear previous dendrogram SVG only (not the whole div)
      const dendroDiv = document.getElementById("dendrogram");
      const oldSvg = dendroDiv.querySelector("svg");
      if (oldSvg) oldSvg.remove();

      // Call the function to create the company details dendrogram
      createDendrogram(data);

    } catch (error) {
      console.error("Error fetching the dendrogram JSON data:", error);
    }
  };

  
  // Build filter UI
  const filterContainer = document.createElement('div');
  filterContainer.id = "feature-filter";
  filterContainer.style.marginTop = "2em";
  filterContainer.style.marginBottom = "0.5em";
  filterContainer.style.width = "100%";
  filterContainer.style.display = "flex";
  filterContainer.style.flexDirection = "row";
  filterContainer.style.justifyContent = "flex-end";
  filterContainer.style.alignItems = "center";

  // Add label as a separate element
  const filterLabel = document.createElement('span');
  filterLabel.innerHTML = "<strong>Filter features:</strong>";
  filterLabel.style.marginRight = "1em";
  // filterContainer.appendChild(filterLabel);

  // Build custom dropdown with checkboxes
  const dropdownContainer = document.createElement('div');
  dropdownContainer.style.position = 'relative';
  dropdownContainer.style.display = 'inline-block';
  dropdownContainer.style.marginRight = "1em";

  const dropdownButton = document.createElement('button');
  dropdownButton.textContent = 'Select Features ▼';
  dropdownButton.style.padding = '0.5em 1em';
  dropdownButton.style.cursor = 'pointer';

  const dropdownMenu = document.createElement('div');
  dropdownMenu.style.display = 'none';
  dropdownMenu.style.position = 'absolute';
  dropdownMenu.style.background = '#fff';
  dropdownMenu.style.border = '1px solid #ccc';
  dropdownMenu.style.boxShadow = '0 2px 8px rgba(0,0,0,0.15)';
  dropdownMenu.style.zIndex = 100;
  dropdownMenu.style.minWidth = '180px';
  dropdownMenu.style.padding = '0.5em 1em';
  dropdownMenu.style.maxHeight = '250px';
  dropdownMenu.style.overflowY = 'auto';

  // Add checkboxes for each feature
  availableFeatures.forEach(f => {
    const label = document.createElement('label');
    label.style.display = 'block';
    label.style.cursor = 'pointer';
    label.style.marginBottom = '0.25em';
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.className = 'feature-checkbox';
    checkbox.value = f.key;
    checkbox.checked = true;
    label.appendChild(checkbox);
    label.appendChild(document.createTextNode(' ' + f.label));
    dropdownMenu.appendChild(label);
  });

  // Toggle dropdown menu
  dropdownButton.addEventListener('click', function(e) {
    e.stopPropagation();
    dropdownMenu.style.display = dropdownMenu.style.display === 'block' ? 'none' : 'block';
  });

  // Hide dropdown when clicking outside
  document.addEventListener('click', function() {
    dropdownMenu.style.display = 'none';
  });

  // Prevent closing when clicking inside the menu
  dropdownMenu.addEventListener('click', function(e) {
    e.stopPropagation();
  });

  // Listen for checkbox changes
  dropdownMenu.querySelectorAll('.feature-checkbox').forEach(cb => {
    cb.addEventListener('change', fetchDendrogramData);
  });

  dropdownContainer.appendChild(dropdownButton);
  dropdownContainer.appendChild(dropdownMenu);

  // Create the input box for top_n
  const topNContainer = document.createElement('div');
  topNContainer.style.marginLeft = "2em";
  topNContainer.style.display = "inline-block";
  topNContainer.innerHTML = `
    <label for="top-n-input" style="font-weight:500;">Companies per feature:&nbsp;</label>
    <input type="number" id="top-n-input" min="1" max="20" value="2" style="width:3em;">
  `;

  // Add to filter container
  filterContainer.appendChild(dropdownContainer);
  filterContainer.appendChild(topNContainer);

  // Insert filter bar directly after the "Similar features" headline
  const dendroDiv = document.getElementById("dendrogram");
  dendroDiv.parentNode.insertBefore(filterContainer, dendroDiv);
  // Add event listener for top-n input
  document.getElementById('top-n-input').addEventListener('change', fetchDendrogramData);

  // Function to get selected features
  function getSelectedFeatures() {
    return Array.from(document.querySelectorAll('.feature-checkbox:checked')).map(cb => cb.value);
  }

  // Function to fetch the company details JSON data
  const fetchCompanyData = async () => {
    try {
      const response = await fetch(jsonPath);
      const data = await response.json();

      // Display competitors
      displayCompetitors(data);

    } catch (error) {
      console.error("Error fetching the company details JSON data:", error);
    }
  };


  // Function to validate and sanitize URLs for security
  const isValidAndSecureUrl = (url) => {
    // Handle null, undefined, empty, or non-string values
    if (!url || typeof url !== 'string') {
      return false;
    }

    // Remove any whitespace
    url = url.trim();

    // Check if URL is empty after trimming
    if (!url) {
      return false;
    }

    // Handle common placeholder values that indicate no URL
    const placeholderValues = ['none', 'null', 'undefined', 'n/a', 'na', 'tbd', 'tba', 'unknown', ''];
    if (placeholderValues.includes(url.toLowerCase())) {
      return false;
    }

    // Auto-prefix with https:// if no protocol is specified
    if (!url.toLowerCase().startsWith('http://') && !url.toLowerCase().startsWith('https://')) {
      url = 'https://' + url;
    }

    try {
      const urlObject = new URL(url);

      // Only allow HTTPS protocol (enforcing secure connections)
      if (urlObject.protocol !== 'https:') {
        console.warn(`Blocked non-HTTPS URL: ${url}`);
        return false;
      }

      // Block suspicious or dangerous domains
      const hostname = urlObject.hostname.toLowerCase();

      // Block localhost, IP addresses, and private network ranges
      const blockedPatterns = [
        /^localhost$/i,
        /^127\./,
        /^192\.168\./,
        /^10\./,
        /^172\.(1[6-9]|2[0-9]|3[01])\./,
        /^\[::1\]$/,
        /^0\.0\.0\.0$/,
        /^\d+\.\d+\.\d+\.\d+$/, // Block direct IP addresses
      ];

      if (blockedPatterns.some(pattern => pattern.test(hostname))) {
        console.warn(`Blocked potentially unsafe hostname: ${hostname}`);
        return false;
      }

      // Block suspicious file extensions that could be dangerous
      const dangerousExtensions = ['.exe', '.bat', '.cmd', '.com', '.scr', '.pif', '.vbs', '.js'];
      const pathname = urlObject.pathname.toLowerCase();
      if (dangerousExtensions.some(ext => pathname.endsWith(ext))) {
        console.warn(`Blocked URL with dangerous file extension: ${url}`);
        return false;
      }

      // Block data: and javascript: protocols (though URL constructor should catch these)
      if (url.toLowerCase().startsWith('data:') || url.toLowerCase().startsWith('javascript:')) {
        console.warn(`Blocked dangerous protocol in URL: ${url}`);
        return false;
      }

      // Additional validation: ensure hostname has at least one dot (basic domain structure)
      if (!hostname.includes('.')) {
        console.warn(`Blocked invalid hostname structure: ${hostname}`);
        return false;
      }

      return true;
    } catch (error) {
      console.warn(`Invalid URL format: ${url}`, error);
      return false;
    }
  };

  // Function to safely open URL with additional security measures
  const safeOpenUrl = (url, companyName) => {
    // Auto-prefix with https:// if no protocol is specified (same logic as validation)
    if (!url.toLowerCase().startsWith('http://') && !url.toLowerCase().startsWith('https://')) {
      url = 'https://' + url;
    }

    if (!isValidAndSecureUrl(url)) {
      alert(`Sorry, the URL for ${companyName} appears to be invalid or unsafe and cannot be opened.`);
      return;
    }

    try {
      // Open in new tab with security features
      const newWindow = window.open('', '_blank');

      if (newWindow) {
        // Set security properties before navigation
        newWindow.opener = null; // Prevent access to parent window
        newWindow.location.href = url;
      } else {
        // Fallback if popup was blocked
        alert(`Popup blocked. Please allow popups for this site or manually visit: ${url}`);
      }
    } catch (error) {
      console.error('Error opening URL:', error);
      alert(`Unable to open the website for ${companyName}. Please try again later.`);
    }
  };

  // Function to display competitors
  const displayCompetitors = (data) => {
    const container = document.getElementById('competitors-container');

    if (data.similar_companies && data.similar_companies_explanation) {
      const companies = data.similar_companies;
      const explanations = data.similar_companies_explanation;
      const urls = data.similar_companies_urls || []; // Get URLs array, default to empty array if not available

      // Match companies with their corresponding explanations and URLs
      companies.forEach((company, index) => {
        const competitorCard = document.createElement('div');
        competitorCard.className = 'competitor-card';

        // Use the explanation at the same index, or fall back to the first one if not enough explanations
        const explanation = explanations[index] || explanations[0] || 'No explanation available';

        // Get the URL at the same index, if available
        const rawUrl = urls[index];

        // Check if we have a meaningful URL (not just a placeholder)
        const hasValidUrl = rawUrl &&
          typeof rawUrl === 'string' &&
          rawUrl.trim() &&
          !['none', 'null', 'undefined', 'n/a', 'na', 'tbd', 'tba', 'unknown'].includes(rawUrl.trim().toLowerCase());

        const isUrlValid = hasValidUrl && isValidAndSecureUrl(rawUrl);

        // Add click functionality only if URL is valid and secure
        if (isUrlValid) {
          competitorCard.style.cursor = 'pointer';
          competitorCard.addEventListener('click', (e) => {
            e.preventDefault();
            safeOpenUrl(rawUrl, company);
          });

          // Add a visual indicator that the card is clickable
          competitorCard.title = `Click to securely visit ${company}'s website`;
        } else if (hasValidUrl && !isUrlValid) {
          // Log warning for URLs that exist but are invalid/unsafe
          console.warn(`Invalid or unsafe URL for ${company}: ${rawUrl}`);
        }

        competitorCard.innerHTML = `
          <div class="competitor-name">${company}</div>
          <div class="competitor-explanation">${explanation}</div>
          ${isUrlValid ? '<div class="competitor-url-indicator">🔗 Click to visit website</div>' : ''}
        `;

        container.appendChild(competitorCard);
      });
    } else {
      container.innerHTML = '<p>No competitor data available.</p>';
    }
  };

  // Update the handlers to use a timeout for hiding
  function handleDendroMouseOver(event, d) {
    if (!d.children && d.data.name) {
      tooltip.innerHTML = `
        <strong>${d.data.name}</strong><br>
        <em>${d.data.short_description || ""}</em><br>
        <strong>Feature value:</strong> ${d.data.feature_value || ""}<br>
        ${d.data.website ? `<a href="${d.data.website}" target="_blank" rel="noopener noreferrer">${d.data.website}</a>` : ""}
      `;
      clearTimeout(tooltipHideTimeout);
      tooltip.style.display = "block";
      tooltip.style.left = (event.pageX + 10) + "px";
      tooltip.style.top = (event.pageY + 10) + "px";
    }
  }

  function handleDendroMouseMove(event) {
    tooltip.style.left = (event.pageX + 10) + "px";
    tooltip.style.top = (event.pageY + 10) + "px";
  }

  function handleDendroMouseOut() {
    tooltipHideTimeout = setTimeout(() => {
      tooltip.style.display = "none";
    }, 100);
  }

  // Function to create the dendrogram using the fetched data
  const createDendrogram = (data) => {
    const width = 800;
    const height = 800;
    const radius = width / 2.5;

    const tree = d3.cluster()
      .size([2 * Math.PI, radius - 100]);

    // Filter dendrogram children based on selected features
    const selectedFeatures = getSelectedFeatures().map(dendroFeatureLabel);
    if (data.children) {
      data.children = data.children.filter(child => selectedFeatures.includes(child.name));
    }

    const root = d3.hierarchy(data)
      .sort((a, b) => d3.ascending(a.data.name, b.data.name));

    tree(root);

    const svg = d3.select("#dendrogram").append("svg")
      .attr("width", width)
      .attr("height", height)
      .attr("viewBox", [-width / 2, -height / 2, width, height])
      .style("font", "10px sans-serif");

    const link = svg.append("g")
      .attr("fill", "none")
      .attr("stroke-opacity", 0.4)
      .attr("stroke-width", 1.5)
      .selectAll("path")
      .data(root.links())
      .join("path")
      .attr("stroke", d => d.target.children ? "#555" : "#999")
      .attr("d", d3.linkRadial()
        .angle(d => d.x)
        .radius(d => d.y));

    const node = svg.append("g")
      .selectAll("g")
      .data(root.descendants())
      .join("g")
      .attr("transform", d =>
        `rotate(${d.x * 180 / Math.PI - 90})
              translate(${d.y},0)`
      );

    node.append("circle")
      .attr("fill", d => d.children ? "#555" : "#999")
      .attr("r", 2.5)
      .on("mouseover", handleDendroMouseOver)
      .on("mousemove", handleDendroMouseMove)
      .on("mouseout", handleDendroMouseOut);

    node.append("text")
      .attr("dy", "0.31em")
      .attr("x", d => d.x < Math.PI === !d.children ? 6 : -6)
      .attr("text-anchor", d => d.x < Math.PI === !d.children ? "start" : "end")
      .attr("transform", d => d.x >= Math.PI ? "rotate(180)" : null)
      .text(d => d.data.name)
      .on("mouseover", handleDendroMouseOver)
      .on("mousemove", handleDendroMouseMove)
      .on("mouseout", handleDendroMouseOut)
      .clone(true).lower()
      .attr("stroke", "white");
  };

  // Fetch both data sources when the script loads
  fetchCompanyData();
  fetchDendrogramData();

});
