document.addEventListener('DOMContentLoaded', function () {
    initializeNextButton();
    initializeSplide();
    initializeModel();
    initializeArchetypeHandlers();
    initializeHarvardHandlers();
});

// Configuration objects for better maintainability
const ARCHETYPE_CONFIG = [
    { selector: '.effiency-Item', section: '.efficiency-section' },
    { selector: '.waste-value-item', section: '.waste-value-section' },
    { selector: '.substitution-item', section: '.substitution-section' },
    { selector: '.functionality-item', section: '.functionally-section' },
    { selector: '.stewardship-item', section: '.stewardship-section' },
    { selector: '.sufficiency-item', section: '.sufficiency-section' },
    { selector: '.repurpose-item', section: '.repurpose-section' },
    { selector: '.scalability-item', section: '.scalability-section' }
];

const HARVARD_CONFIG = Array.from({ length: 20 }, (_, i) => ({
    selector: `#harvard-model-${i + 1}-section`,
    section: `#harvard-model-${i + 1}`
}));


const CLOSE_SECTIONS = [
    '.efficiency-section',
    '.waste-value-section',
    '.substitution-section',
    '.functionally-section',
    '.stewardship-section',
    '.sufficiency-section',
    '.repurpose-section',
    '.scalability-section'
];

const STATUS_CONFIG = {
    bothActive: { selected: '2 selected', pending: '61 pending' },
    gallenOnly: { selected: '1 selected', pending: '54 pending' },
    archetypesOnly: { selected: '1 selected', pending: '7 pending' },
    noneActive: { selected: '0 selected', pending: '0 pending' }
};

function initializeNextButton() {
    // Initialize Splide without loop
    var splide = new Splide('#splide1', {
        perPage: 1,
        perMove: 1,
        pagination: false,
        arrows: false,
    }).mount();

    // Create custom Next button if not already present
    const nextButton = document.querySelector('.splide__arrow--next') || createNextButton();

    function createNextButton() {
        const button = document.createElement('button');
        button.className = 'splide__arrow splide__arrow--next';
        button.innerHTML = '<i class="fas fa-chevron-right"></i>';
        document.querySelector('.splide').appendChild(button);
        return button;
    }

    // Custom navigation logic for looping through slides
    nextButton.addEventListener('click', function () {
        const currentIndex = splide.index;
        const totalSlides = splide.length;

        if (currentIndex < totalSlides - 1) {
            splide.go(currentIndex + 1);
        } else {
            splide.go(0);
        }
    });
}

function handleHarvardToggle() {
    const harvardSection = document.querySelector('.harvard-models-section');
    const toggleButton = document.querySelector('#harvard-models');
    const isCurrentlyHidden = harvardSection.style.display === 'none' || harvardSection.style.display === '';

    if (isCurrentlyHidden) {
        harvardSection.style.display = 'flex';
        toggleButton.classList.add('active');
    } else {
        harvardSection.style.display = 'none';
        toggleButton.classList.remove('active');
        hideAllHarvardSections();
    }
}

function initializeHarvardHandlers() {
    // Main toggle button
    document.getElementById('harvard-models').addEventListener('click', handleHarvardToggle);

    // Harvard item clicks - using configuration
    HARVARD_CONFIG.forEach(config => {
        const element = document.querySelector(config.selector);
        if (element) {
            element.addEventListener('click', () => toggleSectionDisplay(config.section, hideAllHarvardSections));
        }
    });

    // Close button clicks - using configuration
    CLOSE_SECTIONS.forEach(sectionSelector => {
        const closeButton = document.querySelector(`${sectionSelector} .close-icon-i`);
        if (closeButton) {
            closeButton.addEventListener('click', () => toggleSectionVisibility(sectionSelector));
        }
    });
}

function initializeArchetypeHandlers() {
    // Main toggle button
    document.getElementById('toggle-archetypes').addEventListener('click', handleArchetypeToggle);

    // Archetype item clicks - using configuration
    ARCHETYPE_CONFIG.forEach(config => {
        const element = document.querySelector(config.selector);
        if (element) {
            element.addEventListener('click', () => toggleSectionDisplay(config.section, hideAllArchetypeSections));
        }
    });

    // Close button clicks - using configuration
    CLOSE_SECTIONS.forEach(sectionSelector => {
        const closeButton = document.querySelector(`${sectionSelector} .close-icon-i`);
        if (closeButton) {
            closeButton.addEventListener('click', () => toggleSectionVisibility(sectionSelector));
        }
    });
}

function handleArchetypeToggle() {
    const archetypeSection = document.querySelector('.archetype-categories');
    const toggleButton = document.querySelector('#toggle-archetypes');
    const isCurrentlyHidden = archetypeSection.style.display === 'none' || archetypeSection.style.display === '';

    if (isCurrentlyHidden) {
        archetypeSection.style.display = 'flex';
        toggleButton.classList.add('active');
    } else {
        archetypeSection.style.display = 'none';
        toggleButton.classList.remove('active');
        hideAllArchetypeSections();
    }
}

function hideAllArchetypeSections() {
    const allSections = document.querySelectorAll('.archetype-categories-lists > div');
    allSections.forEach(section => {
        section.style.display = 'none';
    });
}

function hideAllHarvardSections() {
    const allSections = document.querySelectorAll('.harvard-details-container > div');
    allSections.forEach(section => {
        section.style.display = 'none';
    });
}

function toggleSectionDisplay(sectionSelector, hideRest) {
    const section = document.querySelector(sectionSelector);
    if (!section) return;

    const isCurrentlyHidden = section.style.display === 'none' || section.style.display === '';

    if (isCurrentlyHidden) {
        hideRest();
        section.style.display = 'block';
    } else {
        section.style.display = 'none';
    }
}

function toggleSectionVisibility(sectionSelector) {
    const section = document.querySelector(sectionSelector);
    if (!section) return;

    const isCurrentlyHidden = section.style.display === 'none' || section.style.display === '';
    section.style.display = isCurrentlyHidden ? 'block' : 'none';
}

function toggleModelDetails(modelId) {
    const className = `selected-model-${capitalizeFirstLetter(modelId)}`;
    const selectedSection = document.querySelector(`.${className}`);

    if (selectedSection) {
        const isCurrentlyVisible = selectedSection.style.display === 'block';
        hideAllDetailsSections();

        if (!isCurrentlyVisible) {
            selectedSection.style.display = 'block';
            setupLinks(selectedSection);
        }
    }
}

function hideAllDetailsSections() {
    const allSections = document.querySelectorAll('.details-section > div');
    allSections.forEach(section => section.style.display = 'none');
}

function setupLinks(selectedSection) {
    if (!selectedSection) return;

    const links = selectedSection.querySelectorAll('.links div');
    const contentSections = selectedSection.querySelectorAll('.linked-details-content > div');

    links.forEach(link => {
        link.addEventListener('click', function () {
            // Deactivate all links and hide all content
            links.forEach(btn => btn.classList.remove('active-link'));
            contentSections.forEach(content => content.style.display = 'none');

            // Activate clicked link and show corresponding content
            this.classList.add('active-link');
            const contentClass = this.classList[0];
            const selectedContent = selectedSection.querySelector(`.linked-details-content .${contentClass}`);

            if (selectedContent) {
                selectedContent.style.display = 'block';
            }
        });
    });
}

function initializeSplide() {
    document.getElementById('gallen-models').addEventListener('click', handleGallenModelsToggle);

    // Event delegation for handling clicks on images within splide
    document.querySelector('.splide').addEventListener('click', function (event) {
        if (event.target.tagName === 'IMG') {
            const modelId = event.target.id.replace('Image', '');
            toggleModelDetails(modelId);
        }
    });
}

function handleGallenModelsToggle() {
    const splideSection = document.querySelector('.splide');
    const isVisible = splideSection.style.display === 'block';

    splideSection.style.display = isVisible ? 'none' : 'block';
    this.classList.toggle('active');
    hideAllDetailsSections();
}



function initializeModel() {
    const triggerButton = sessionStorage.getItem('triggerButton');
    const modelToClick = sessionStorage.getItem('modelToClick');

    if (triggerButton) {
        setTimeout(() => {
            const button = document.getElementById(triggerButton);
            if (button) {
                button.click();

                if (modelToClick) {
                    setTimeout(() => {
                        clickMatchingBusinessModel(triggerButton, modelToClick);
                    }, 300);
                }
            }

            // Clear stored triggers
            sessionStorage.removeItem('triggerButton');
            sessionStorage.removeItem('modelToClick');
        }, 100);
    }
}

function clickMatchingBusinessModel(modelType, modelName) {
    const targetName = modelName.toLowerCase().trim();
    const headlineTexts = document.querySelectorAll('.headline-text');

    for (let headlineElement of headlineTexts) {
        const headlineText = headlineElement.innerText.toLowerCase().trim();

        if (isTextMatch(headlineText, targetName)) {
            const selectedModelElement = findSelectedModelElement(headlineElement, modelType);

            if (selectedModelElement) {
                let modelId;

                if (modelType == "harvard-models") {
                    const parentDiv = selectedModelElement.closest('.harvard-model-detail');
                    if (parentDiv && parentDiv.id) {
                        const match = parentDiv.id.match(/harvard-model-(\d+)/);
                        if (match) {
                            modelId = match[1];
                        }
                    }
                } else {
                    modelId = extractModelId(selectedModelElement);
                }

                if (modelId) {
                    executeModelAction(modelType, modelId, selectedModelElement);
                    return;
                }
            }
        }
    }
}

function findSelectedModelElement(headlineElement, modelType) {
    let currentElement = headlineElement;

    while (currentElement && currentElement !== document.body) {
        currentElement = currentElement.parentElement;

        if (currentElement && currentElement.className) {
            const classNames = currentElement.className.split(' ');
            for (let className of classNames) {
                searchString = modelType === 'harvard-models' ? 'harvard-model-' : 'selected-model-';
                if (className.startsWith(searchString)) {
                    return currentElement;
                }
            }
        }
    }

    return null;
}

function extractModelId(selectedModelElement) {
    const classNames = selectedModelElement.className.split(' ');

    for (let className of classNames) {
        if (className.startsWith('selected-model-')) {
            const modelId = className.replace('selected-model-', '');
            return modelId;
        }
    }

    return null;
}

function executeModelAction(modelType, modelId, selectedModelElement) {
    if (modelType === 'toggle-archetypes') {
        if (typeof toggleSectionDisplay === 'function') {
            toggleSectionDisplay(`.${modelId}-section`, hideAllArchetypeSections);
        } else {
            selectedModelElement.click?.();
        }
    } else if (modelType === 'gallen-models') {
        if (typeof toggleModelDetails === 'function') {
            toggleModelDetails(modelId);
        } else {
            selectedModelElement.click?.();
        }
    } else if (modelType === 'harvard-models') {
        if (typeof toggleSectionDisplay === 'function') {
            toggleSectionDisplay(`#harvard-model-${modelId}`, hideAllHarvardSections);
        } else {
            selectedModelElement.click?.();
        }
    }
}

function isTextMatch(text1, text2) {
    if (text1 === text2) return true;

    // Remove common words and check
    const cleanText1 = cleanText(text1);
    const cleanText2 = cleanText(text2);

    if (cleanText1 === cleanText2) return true;

    // Check if one contains the other (with at least 3 characters)
    if (cleanText1.length >= 3 && cleanText2.length >= 3) {
        return cleanText1.includes(cleanText2) || cleanText2.includes(cleanText1);
    }

    return checkCommonMappings(text1, text2);
}

function cleanText(text) {
    return text.replace(/\b(and|or|the|a|an|with|from|to|of|in|on|at)\b/g, '')
        .replace(/\s+/g, ' ')
        .trim();
}

function checkCommonMappings(text1, text2) {
    const commonMappings = {
        'add-on': ['addon', 'add on'],
        'freemium': ['free', 'premium'],
        'subscription': ['recurring', 'monthly'],
        'marketplace': ['platform', 'market'],
        'waste': ['circular', 'recycling'],
        'substitute': ['replacement', 'alternative'],
        'renewable': ['sustainable', 'green']
    };

    for (let [key, synonyms] of Object.entries(commonMappings)) {
        const text1HasTerm = text1.includes(key) || synonyms.some(s => text1.includes(s));
        const text2HasTerm = text2.includes(key) || synonyms.some(s => text2.includes(s));

        if (text1HasTerm && text2HasTerm) {
            return true;
        }
    }

    return false;
}

// Utility function to capitalize the first letter of a string
function capitalizeFirstLetter(string) {
    return string.charAt(0).toUpperCase() + string.slice(1);
}