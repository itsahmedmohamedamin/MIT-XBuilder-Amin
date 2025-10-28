from enum import Enum
from PIL import Image
import typing_extensions as typing
from typing import List


class LlmType(Enum):
    LLama3 = "llama3"
    LLava = "llava"
    Gemini15 = "gemini-1.5-flash"
    GPT4 = "gpt-4o-mini"
    Gemini25 = "gemini-2.5-flash-preview-05-20"


class FeaturePrefix(Enum):
    Website = "website_feature_set."
    PitchDeck = "pitch_deck_feature_set."


class ScoreMapping(Enum):
    Low = 1
    Medium = 2
    High = 3


class WebsitePipelineConfiguration(Enum):
    TextOnly = "Text Only"
    TextAndScreenshots = "Text And Screenshot"
    TextAndHtml = "Text And HTML"


class PitchPipelineConfiguration(Enum):
    OCRAndImages = "OCR And Images"
    OCROnly = "OCR Only"
    ImagesOnly = "Images Only"


class RawExtraction:
    def __init__(self, raw_text):
        self.raw_text = raw_text


class LlmInput:
    def __init__(
        self,
        prompt: str,
        text_data: str,
        image_data: Image.Image | list[Image.Image] = None,
        short_prompt: str = "",
    ):
        self.prompt = prompt
        self.text_data = text_data
        self.image_data = image_data
        self.short_prompt = short_prompt


class HTMLExtraction(RawExtraction):
    def __init__(
        self,
        landing_page: str,
        links: set[str],
        snapshot_timestamp: int,
        url: str,
        product_text: str,
        pricing_text: str,
        team_text: str,
        raw_text: str,
        screenshots: list[Image],
        image_paths: list[str],
    ):
        super().__init__(raw_text)
        self.landing_page = landing_page
        self.links = links
        self.snapshot_timestamp = snapshot_timestamp
        self.url = url
        self.product_text = product_text
        self.pricing_text = pricing_text
        self.team_text = team_text
        self.screenshots = screenshots
        self.image_paths = image_paths


class FeatureSet(typing.TypedDict):
    product_category: str | None
    industry: str | None
    has_already_customers: bool | None
    locations: List[str] | None
    has_free_tier: bool | None
    employee_count: int | None
    number_of_founders: int | None
    cb_industry: str | None
    cb_company_type: str | None
    short_summary: str | None
    problem: str | None
    solution: str | None
    advise_for_success: str | None
    product_features: List[str] | None
    name: str | None
    funding_stage: str | None
    website: str | None


class PredictionSet(typing.TypedDict):
    innovativeness: str | None
    scalability: str | None
    competition_intensity: str | None
    feasibility: str | None
    environmental_sustainability: str | None
    desirability: str | None
    viability: str | None
    success_score_llm: str | None
    innovativeness_explanation: str | None
    scalability_explanation: str | None
    competition_intensity_explanation: str | None
    feasibility_explanation: str | None
    environmental_sustainability_explanation: str | None
    desirability_explanation: str | None
    viability_explanation: str | None
    success_score_llm_explanation: str | None
    problem_solution_fit_score: str | None
    problem_solution_fit_score_explanation: str | None
    product_hype_cycle_category: str | None
    product_hype_cycle_category_explanation: str | None
    harvard_business_model: str | None
    harvard_business_model_explanation: str | None
    st_gallen_business_model: str | None
    st_gallen_business_model_explanation: str | None
    sustainable_business_model: str | None
    sustainable_business_model_explanation: str | None
    archetype: str | None
    archetype_explanation: str | None
    revenue_model: str | None
    revenue_model_explanation: str | None
    sales_model: str | None
    sales_model_explanation: str | None
    similar_companies: List[str] | None
    similar_companies_explanation: List[str] | None
    similar_companies_urls: List[str] | None


class BusinessModelCanvasSet(typing.TypedDict):
    key_partners: List[str] | None
    key_partners_explanation: List[str] | None
    key_activities: List[str] | None
    key_activities_explanation: List[str] | None
    key_resources: List[str] | None
    key_resources_explanation: List[str] | None
    value_propositions: List[str] | None
    value_propositions_explanation: List[str] | None
    customer_relationships: List[str] | None
    customer_relationships_explanation: List[str] | None
    channels: List[str] | None
    channels_explanation: List[str] | None
    customer_segments: List[str] | None
    customer_segments_explanation: List[str] | None
    cost_structure: List[str] | None
    cost_structure_explanation: List[str] | None
    revenue_streams: List[str] | None
    revenue_streams_explanation: List[str] | None


class SentimentEmotionSet(typing.TypedDict):
    language_used: List[str]
    emotions: List[str]


class VisualFeatureSetWebsite(typing.TypedDict):
    navigation_bar_present: bool
    search_bar_present: bool
    branding_present: bool
    is_grammatically_correct: bool
    colors_on_website: List[str]
    color_temperature: str
    is_visual_overload: bool
    has_contrasting_colors: bool
    number_of_images: int
    number_of_different_fonts_used: int
    text_to_space_ratio: int
    follows_golden_ratio: bool
    follows_rule_of_thirds: bool
    balance: str
    emphasizes_call_to_action: bool


class VisualFeatureSetPitchDeck(typing.TypedDict):
    agenda_points: List[str]
    # agenda_points_pages: List[int]
    ten_building_blocks: List[str]
    sequoia_blocks: List[str]
    summary_slide: bool
    full_sentence_headings: bool
    company_logo_used: bool
    colors_used: List[int]
    three_color_palette: bool
    color_scheme: str
    contrast: str
    heading_included: bool
    grid_layout: bool
    font_size_headings: str
    font_size_body: str
    font_size_consistent: bool
    font_for_body_for_highlights: bool
    no_stock_images: bool
    count_of_visuals_used: int
    overall_visual_appeal: int
    overall_convincingness: int
    overall_venture_evaluation: int


class PlayfulFeatureSetWebsite(typing.TypedDict):
    founders_ex_big_3: bool
    founders_ex_faang: bool
    founders_ex_elite_college: bool
    top_vc_investors_namedrop: bool
    current_user_base: int
    fortune500_namedrop: bool
    buzzword_bingo_count: int
    corporate_jargon_count: int
    call_to_action_count: int
    stock_images_count: int


class PlayfulFeatureSetPitchDeck(typing.TypedDict):
    founders_ex_big_3: bool
    founders_ex_faang: bool
    founders_ex_elite_college: bool
    top_vc_investors_namedrop: bool
    current_user_base: int
    fortune500_namedrop: bool
    buzzword_bingo_count: int
    corporate_jargon_count: int
    call_to_action_count: int
    stock_images_count: int
    slide_title_excitement_count: int
    logo_soup_count: int
    next_big_thing_counter: int
