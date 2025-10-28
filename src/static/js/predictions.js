document.addEventListener('DOMContentLoaded', function () {
  const textToPercentage = {
    'Low': 33,
    'Medium': 66,
    'High': 100
  };

  // Adjust color mapping for Competition Intensity
  function animateCircle(circleId, numberId, text) {
    const circle = document.querySelector(`#${circleId}`);
    const numberText = document.querySelector(`#${numberId}`);
    const radius = circle.r.baseVal.value;
    const circumference = 2 * Math.PI * radius;
    const targetPercentage = textToPercentage[text] || 0;

    circle.style.strokeDasharray = `${circumference}`;
    circle.style.strokeDashoffset = `${circumference}`;

    let strokeColor;

    // Reverse colors only for Competition Intensity (assuming 'circle3' is its ID)
    if (circleId === 'circle3') {
      if (text === 'Low') {
        strokeColor = '#76c32f'; // Green
      } else if (text === 'Medium') {
        strokeColor = '#f3672d'; // Orange
      } else if (text === 'High') {
        strokeColor = '#cd1620'; // Red
      }
    } else {
      if (text === 'Low') {
        strokeColor = '#cd1620'; // Red
      } else if (text === 'Medium') {
        strokeColor = '#f3672d'; // Orange
      } else if (text === 'High') {
        strokeColor = '#76c32f'; // Green
      }
    }

    circle.style.stroke = strokeColor;

    let currentPercentage = 0;
    const interval = setInterval(() => {
      if (currentPercentage >= targetPercentage) {
        clearInterval(interval);
        numberText.innerHTML = text;
      } else {
        currentPercentage += 1;
        const offset = circumference - (currentPercentage / 100) * circumference;
        circle.style.strokeDashoffset = offset;
        numberText.innerHTML = `${currentPercentage}%`;
      }
    }, 20);
  }

  function fetchAndDisplayData(jsonPath) {
    fetch(jsonPath)
      .then(response => response.json())
      .then(data => {
        // Update Feature Profile title
        const featureTitle = document.querySelector('.feature-title');
        if (featureTitle && data.name) {
          featureTitle.textContent += ` for ${data.name}`;
        }

        const industryElement = document.querySelector('.industry-sector');
        const chimneyIcon = document.querySelector('.fa-house-chimney');

        if (industryElement && chimneyIcon) {
          if (data.cb_industry) {
            industryElement.textContent = data.cb_industry
              .toLowerCase()
              .replace(/\b\w/g, char => char.toUpperCase());
          } else {
            industryElement.style.display = 'none';
            chimneyIcon.style.display = 'none';
          }
        }

        // Insert main problem text
        const mainProblemText = document.querySelector('.main-problem-text');
        if (mainProblemText && data.problem) {
          const mainProblemParagraph = document.createElement('p');
          mainProblemParagraph.textContent = data.problem;
          mainProblemText.appendChild(mainProblemParagraph);
        }

        // Insert features text
        const featuresTextContainer = document.querySelector('.features-text');
        if (featuresTextContainer && Array.isArray(data.product_features)) {
          data.product_features.forEach(feature => {
            const featureParagraph = document.createElement('p');
            featureParagraph.textContent = feature;
            featuresTextContainer.appendChild(featureParagraph);
          });
        }

        // Animate the circles
        animateCircle('circle1', 'number1', data.innovativeness_score_mapping);
        animateCircle('circle2', 'number2', data.scalability_score_mapping);
        animateCircle('circle3', 'number3', data.competition_intensity_score_mapping);
        animateCircle('circle4', 'number4', data.success_score_calculated_score_mapping);
        animateCircle('circle5', 'number5', data.problem_solution_fit_score_score_mapping);

        // Load explanations for tooltips
        loadExplanation('tooltip1', data.innovativeness_explanation);
        loadExplanation('tooltip2', data.scalability_explanation);
        loadExplanation('tooltip3', data.competition_intensity_explanation);
        loadExplanation('tooltip4', data.success_score_llm_explanation);
        loadExplanation('tooltip5', data.problem_solution_fit_score_explanation);
        // Add new tooltips for solution design criteria
        loadExplanation('tooltip-desirability', data.desirability_explanation);
        loadExplanation('tooltip-feasibility', data.feasibility_explanation);
        loadExplanation('tooltip-viability', data.viability_explanation);
        loadExplanation('tooltip-sustainability', data.environmental_sustainability_explanation);

        // Score mapping: maps "Low" → 0, "Medium" → 1, "High" → 2 (column index)
        const scoreToColumnIndex = {
          "Low": 0,
          "Medium": 1,
          "High": 2
        };

        // Score data per criterion
        const criteriaScores = {
          desirability: data.desirability_score_mapping,
          feasibility: data.feasibility_score_mapping,
          viability: data.viability_score_mapping,
          sustainability: data.environmental_sustainability_score_mapping
        };

        console.log(criteriaScores);

        const criteriaList = ['desirability', 'feasibility', 'viability', 'sustainability'];

        criteriaList.forEach((criterion, rowIndex) => {
          const score = criteriaScores[criterion];
          const colIndex = scoreToColumnIndex[score];

          if (colIndex === undefined) return;

          const columnSelector = `.checkboxes .col-4:nth-child(${colIndex + 1}) .boxes .radio-box:nth-child(${rowIndex + 1})`;

          // Remove existing 'checked' classes in that row (all columns)
          document.querySelectorAll(`.checkboxes .col-4 .boxes .radio-box:nth-child(${rowIndex + 1})`)
            .forEach(box => box.classList.remove('checked'));

          const targetBox = document.querySelector(columnSelector);
          if (targetBox) {
            targetBox.classList.add('checked');
          }
        });

        // IMPORTANT: Initialize tooltips after loading all data and explanations
        initializeTooltips();

      })
      .catch(error => console.error('Error fetching content:', error));
  }

  // Get JSON path from URL parameters
  const jsonPath = (typeof jsonPathFromServer !== 'undefined' ? jsonPathFromServer : null);

  if (jsonPath) {
    fetchAndDisplayData(jsonPath);
  } else {
    console.error('No JSON path found.');
  }

  // Function to handle click events on solution items
  function handleItemClick() {
    // Hide checkboxes section
    const checkboxesSection = document.querySelector('.checkboxes');
    if (checkboxesSection) checkboxesSection.style.display = 'none';

    // Show corresponding description box
    const descriptions = document.querySelectorAll('.solution-box');
    descriptions.forEach(desc => desc.style.display = 'none'); // Hide all descriptions

    const targetBox = document.getElementById(this.dataset.box); // Find the target box
    if (targetBox) {
      targetBox.style.display = 'block'; // Show the relevant description
    }
  }

  // Attach event listener to each solution item
  const solutionItems = document.querySelectorAll('.solution-item');
  solutionItems.forEach(item => {
    item.addEventListener('click', handleItemClick);
  });
});