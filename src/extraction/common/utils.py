import datetime
import os
import csv
from collections import Counter
from common.paths import BASE_PATH
from enum import Enum
from sys import platform
import typing_extensions as typing

if platform == "linux" or platform == "linux2":
    proxies = {}
else:
    proxies = {}


class FeatureType(Enum):
    CATEGORICAL = 1
    NUMERIC = 2
    TEXT = 3
    NUMERIC_SCALE_EXPLAINED = 4
    LIST = 5
    CATEGORICAL_LIST = 6
    NUMERIC_SCALE = 7
    CATEGORICAL_EXPLAINED = 8
    LIST_EXPLAINED = 9
    TEXT_EXPLAINED = 10


cb_company_type = ["non-profit", "for-profit"]

# https://support.crunchbase.com/hc/en-us/articles/360043146954-What-Industries-are-included-in-Crunchbase
cb_industries = [
    "Administrative Services (Description: Companies that are primarily engaged in providing a range of day-to-day office administrative services, such as financial planning; billing and record keeping; and physical distribution and logistics, for others on a contract or fee basis)",
    "Advertising (Description: Companies that create and manage the connection between companies, products, and consumers, translating their clients' messages into effective campaigns)",
    "Agriculture and Farming (Description: Companies that encompass all aspects of food production)",
    "Apps (Description: Companies that build applications)",
    "Artificial Intelligence (Description: Companies that concern themselves with the simulation of human intelligence in machines)",
    "Biotechnology (Description: The broad area of biology involving living systems and organisms to develop or make products, or any technological application that uses biological systems, living organisms, or derivatives thereof, to make or modify products or processes for specific use)",
    "Blockchain & Cryptocurrency (Description: Companies that relate to decentralized digital currencies or the ledgers on which decentralized financial transactions are recorded)",
    "Clothing and Apparel (Description: Companies that design and sell clothing, footwear, and accessories)",
    "Commerce and Shopping (Description: Companies involved in the buying and selling of goods by consumers and/or businesses)",
    "Community and Lifestyle (Description: Companies that are set up and run by its founders primarily with the aim of sustaining a particular level of income and no more; or to provide a foundation from which to enjoy a particular lifestyle)",
    "Consumer Electronics (Description: Companies that produce electronic equipment intended for everyday use, typically in private homes)",
    "Consumer Goods (Description: Companies that relate to items purchased by individuals and households rather than by manufacturers and industries)",
    "Content and Publishing (Description: Companies that are involved in the creation of and distribution of content)",
    "Data and Analytics (Description: Companies that analyze raw data in order to make conclusions about that information)",
    "Design (Description: Companies that influence the experience a user has with all of a company's touch points)",
    "Education (Description: Companies that provide instruction and training in a wide variety of subjects)",
    "Energy (Description: Companies who concern themselves with researching and creating new forms of energy)",
    "Events (Description: Companies that have experience in the intricacies and creativity of throwing a memorable and rewarding corporate or social event)",
    "Financial Services (Description: Companies that provide a broad range of businesses that manage money)",
    "Food and Beverage (Description: Companies involved in processing raw food materials, packaging, and distributing them)",
    "Gaming (Description: Companies that involve the development, marketing, and monetization of video games)",
    "Government and Military (Description: Companies that are involved with, make things for, and deal with the government and/or military)",
    "Hardware (Description: Companies concerned with a physical component of any computer or telecommunications system)",
    "Health Care (Description: Companies within the economic system that provide goods and services to treat patients with curative, preventive, rehabilitative, and palliative care)",
    "Information Technology (Description: Companies that deal with computing, including hardware, software, telecommunications and generally anything involved in the transmittal of information or the systems that facilitate communication)",
    "Internet Services (Description: Companies that provide a wide variety of products and services primarily online through their web sites)",
    "Lending and Investments (Description: Companies that concern themselves with providing debt-based funding to individuals and corporations as well as those that assist individuals and corporations with where/how to invest their money)",
    "Manufacturing (Description: Companies that concern themselves with the process of transforming materials or components into finished products that can be sold in the marketplace)",
    "Media and Entertainment (Description: A varied collection of companies that share the production, publication, and distribution of media texts)",
    "Messaging and Telecommunications (Description: Companies that are involved in the transmission of signs, signals, words, messages, etc)",
    "Mobile (Description: Companies that are involved in the manufacturing of mobile phones, including mobile phone handsets and apps)",
    "Music and Audio (Description: Companies that earn money by creating new songs and pieces and selling live concerts and shows, audio and video recordings, compositions and sheet music, and the organizations and associations that aid and represent creators)",
    "Natural Resources (Description: Companies that are concerned with what people can use which comes from the natural environment)",
    "Navigation and Mapping (Description: Companies involved with the processes of monitoring and controlling the movement of a craft or vehicle from one place to another)",
    "Other (Description: None of the industries fit)",
    "Payments (Description: Companies in the massive card-processing industry)",
    "Platforms (Description: Products, services, or technologies that act as a foundation upon which external innovators, organized as innovative business ecosystem, can develop their own complementary products, technologies, or services)",
    "Privacy and Security (Description: Companies that concern themselves with the ability to protect information about personally identifiable information)",
    "Professional Services (Description: Companies in the tertiary sector of the economy requiring special training in the arts or sciences)",
    "Real Estate (Description: Companies that encompass the many facets of property including development, appraisal, marketing, selling, leasing, and management of commercial, industrial, residential, and agricultural properties)",
    "Sales and Marketing (Description: Companies that include operations and activities involved in promoting and selling goods or services and the process or technique of promoting, selling, and distributing a product or service)",
    "Science and Engineering (Description: Companies whose main area of focus revolves around the science and/or engineering fields)",
    "Software (Description: Companies that work on the development, maintenance, and publication of software that are using different business models, mainly either license/maintenance based or cloud based)",
    "Sports (Description: Companies that are involved in producing, facilitating, promoting, or organizing any activity, experience, or business enterprise focused on sports)",
    "Sustainability (Description: Companies concerned with the creation of manufactured products through economically-sound processes that minimize negative environmental impacts while conserving energy and natural resources)",
    "Transportation (Description: Companies that provide services moving people, goods, or the infrastructure to do so)",
    "Travel and Tourism (Description: Companies who are concerned with people traveling for business or pleasure purposes)",
    "Video (Description: Companies that primarily concern themselves with producing video content)",
    # Additional categories
    "Climate Tech (Description: Companies focused on technologies that address climate change and environmental sustainability)",
    "Cybersecurity (Description: Companies that develop technologies and services to protect systems, networks, and data from cyber threats)",
    "E-commerce (Description: Companies that facilitate buying and selling of goods or services over the internet)",
    "FinTech (Description: Companies that use technology to improve and automate financial services and processes)",
    "Health Tech (Description: Companies that apply technology to improve healthcare delivery, diagnostics, and treatment)",
    "InsurTech (Description: Companies that use technology to disrupt and improve the insurance industry)",
    "Legal Tech (Description: Companies that develop technology solutions to enhance or replace traditional legal services)",
    "GovTech (Description: Companies that create technology solutions to improve government operations and public services)",
]

product_categories = [
    "Goods (Description: Goods are tangible items that are produced, stored, transported, marketed, and sold, and they can be physically touched or seen.)",
    "Services (Description: Services are intangible activities or benefits provided by one party to another, often involving time, effort, and expertise.)",
]

# industry categories from official North American Industry Classification System:
# https://www.census.gov/naics/?58967?yearbck=2022
industries = [
    "Agriculture, Forestry, Fishing and Hunting",
    "Mining, Quarrying, and Oil and Gas Extraction",
    "Utilities",
    "Construction",
    "Manufacturing",
    "Wholesale Trade",
    "Retail Trade",
    "Transportation and Warehousing",
    "Information",
    "Finance and Insurance",
    "Real Estate and Rental and Leasing",
    "Professional, Scientific, and Technical Services",
    "Management of Companies and Enterprises",
    "Administrative and Support and Waste Management and Remediation Services",
    "Educational Services",
    "Health Care and Social Assistance",
    "Arts, Entertainment, and Recreation",
    "Accommodation and Food Services",
    "Other Services (except Public Administration)",
    "Public Administration",
]

# Gardner Hype Cycle: https://www.gartner.com/en/articles/what-s-new-in-the-2023-gartner-hype-cycle-for-emerging-technologies
hype_cycle_categories = [
    "Innovation Trigger (Description: A breakthrough sparks initial interest and excitement.)",
    "Peak of Inflated Expectations (Description: Early hype leads to unrealistic expectations and mixed results)",
    "Trough of Disillusionment (Description: Interest declines as initial implementations fail to meet expectations.)",
    "Slope of Enlightenment (Description: Understanding and successful applications of the technology begin to grow.)",
    "Plateau of Productivity (Description: Mainstream adoption takes off, proving the technology's viability and value.)",
]

# business models from e-commerce matrix (generally well-known)
sales_models = ["b2b", "b2c"]

# 20 Harvard business models
harvard_business_models = [
    "Affinity club (Description: Partner with membership associations and other affinity groups to offer a product exclusively to its members, exchanging royalties for access to a larger customer base)",
    "Automation-enabled services (Description: Harness software that automates processes previously requiring human labor and cognition to reduce operating costs)",
    "Brokerage - Conditional mapping (Description: Bring together and facilitate transactions between buyers and sellers, charging a fee for each successful transaction)",
    "Bundling (Description: Make purchasing simple and more complete by packaging related products together)",
    "Crowdsourcing (Description: Outsource tasks to a broad group that contributes content for free in exchange for access to other users' content)",
    "Data-into-assets (Description: Use data management and analysis processes to capture value from having access to or ownership of data)",
    "Digital platforms (Description: Enable value-creating interactions between external producers and consumers through open, participative infrastructure with set governance conditions)",
    "Disintermediation (Description: Deliver directly to the customer a product or service that has traditionally gone through an intermediary)",
    "Fractionalization (Description: Allow users to own part of a product or service but enjoy many of the benefits of full ownership at a fraction of the price.)",
    "Freemium (Description: Offer basic services for free but charge for upgraded or premium services)",
    "Leasing (Description: Make high-margin, high-cost products affordable by having the customer rent rather than buy them)",
    "Low-touch (Description: Offer low-price, low-service version of a traditionally high-end offering)",
    "Negative operating cycle (Description: Generate high profits by maintaining low inventory and having the customer pay up front for a product or service to be delivered in the future)",
    "Pay-as-you-go (Description: Charge the customer for metered services based on actual usage rates)",
    'Razors/blades - Conditional mapping (Description: Offer the higher-margin "razors" for low or no cost to make profits by selling high-volume, low-margin "blades.")',
    'Reverse razors/blades- Conditional mapping (Description: Offer the low-margin "blades" at no or low cost to encourage sales of the higher-margin "razors.")',
    "Product-to-service (Description: Rather than sell the products outright, sell the service the product performs)",
    "Standardization (Description: Provide lower-cost standardized solution to problems that once could be addressed through high-cost customized products or services)",
    "Subscription club (Description: Charge the customer a subscription fee to gain access to a product or service)",
    "User communities (Description: Grant members access to a network, generating revenue through membership fees and advertisements)",
    "Other (Description: This category includes unique or less common business models not covered by the main types listed.)",
]

archetypes = [
    "Maximize material and energy efficiency (Description: Reducing waste, emissions and pollution by doing more with fewer resources. Value proposition: Offering products/services with less material and energy usage. Example models: Lean manufacturing (Toyota), Factor 4 (Interface Inc.), Natural Capitalism (Patagonia))",
    "Create value from waste (Description: Eliminating the concept of waste by turning waste streams into valuable inputs. Value proposition: Eliminating waste by turning waste streams into valuable inputs. Example models: Industrial Symbiosis (Kalundborg Symbiosis), Cradle-to-Cradle (Herman Miller), Closed Loop (TerraCycle))",
    "Substitute with renewables and natural processes (Description: Reducing environmental impacts by replacing finite resources with renewables or natural processes. Value proposition: Providing eco-friendly products/services based on renewable and natural resources. Example models: Substitution with renewable resources (Tesla), Local renewable energy solutions (SolarCity), Environmentally benign materials (Seventh Generation))",
    "Deliver functionality rather than ownership (Description: Providing services that meet user needs without requiring ownership. Value proposition: Offering product access and functionality without the burden of ownership. Example models: Product Service Systems (Zipcar), Service Sharing Models (Airbnb))",
    "Adopt a stewardship role (Description: Taking a proactive role to ensure long-term stakeholder well-being. Value proposition: Providing products/services that actively improve stakeholder well-being. Example models: Upstream Stewardship (Unilever), Downstream Stewardship (Apple))",
    "Encourage Efficiency (Description: Offering solutions that actively reduce consumption and extend product life. Value proposition: Offering solutions that actively reduce consumption. Example models: ESCOs (Schneider Electric), Product durability (Levi's), Second-hand marketplaces (eBay), Frugal models (Tata Nano))",
    "Re-purpose the business for society/environment (Description: Prioritizing societal and environmental benefits over profit. Value proposition: Prioritizing delivery of societal and environmental benefits over profit. Example models: Social Enterprises (TOMS), Non-profit Organizations (Goodwill), Hybrid Business Model (Warby Parker))",
    "Develop scale-up solutions (Description: Delivering sustainable solutions at scale for maximum impact. Value proposition: Delivering sustainable solutions at large scale for maximum benefit. Example models: Franchising (McDonald's), Licensing (Disney), Peer-to-peer (Uber), Crowdsourcing (Kickstarter), Open Innovation (P&G))",
]

st_gallen_business_models = [
    "Add-on (Description: The core offering is priced competitively, but there are numerous extras that drive the final price up. In the end, the costumer pays more than he or she initially assumed. Customers benefit from a variable offer, which they can adapt to their specific needs.)",
    "Affiliation (Description: The focus lies in supporting others to successfully sell products and directly benefit from successful transactions. Affiliates usually profit from some kind of pay-per-sale or pay-per-display compensation. The company, on the other hand, is able to gain access to a more diverse potential customer base without additional active sales or marketing efforts.)",
    "Aikido (Description: Aikido is a Japanese martial art in which the strength of an attacker is used against him or her. As a business model, Aikido allows a company to offer something diametrically opposed to the image and mindset of the competition. This new value proposition attracts customers who prefer ideas or concepts opposed to the mainstream.)",
    "Auction (Description: Auctioning means selling a product or service to the highest bidder. The final price is achieved when a particular end time of the auction is reached or when no higher offers are received. This allows the company to sell at the highest price acceptable to the customer. The customer benefits from the opportunity to influence the price of a product.)",
    "Barter (Description: Barter is a method of exchange in which goods are given away to customers without the transaction of actual money. In return, they provide something of value to the sponsoring organisation. The exchange does not have to show any direct connection and is valued differently by each party.)",
    "Cash Machine (Description: In the Cash Machine concept, the customer pays upfront for the products sold to the customer before the company is able to cover the associated expenses. This results in increased liquidity which can be used to amortise debt or to fund investments in other areas.)",
    "Cross Selling (Description: In this model, services or products from a formerly excluded industry are added to the offerings, thus leveraging existing key skills and resources. In retail especially, companies can easily provide additional products and offerings that are not linked to the main industry on which they were previously focused. Thus, additional revenue can be generated with relatively few changes to the existing infrastructure and assets, since more potential customer needs are met.)",
    "Crowdfunding (Description: A product, project or entire start-up is financed by a crowd of investors who wish to support the underlying idea, typically via the Internet. If the critical mass is achieved, the idea will be realized and investors receive special benefits, usually proportionate to the amount of money they provided.)",
    "Crowdsourcing (Description: The solution of a task or problem is adopted by an anonymous crowd, typically via the Internet. Contributors receive a small reward or have the chance to win a prize if their solution is chosen for production or sale. Customer interaction and inclusion can foster a positive relationship with a company, and subsequently increase sales and revenue.)",
    "Customer Loyalty (Description: Customers are retained and loyalty assured by providing value beyond the actual product or service itself, i.e., through incentive-based programs. The goal is to increase loyalty by creating an emotional connection or simply rewarding it with special offers. Customers are voluntarily bound to the company, which protects future revenue.)",
    "Digitization (Description: This pattern relies on the ability to turn existing products or services into digital variants, and thus offer advantages over tangible products, e.g., easier and faster distribution. Ideally, the digitization of a product or service is realized without harnessing the value proposition which is offered to the customer. In other words: efficiency and multiplication by means of digitization does not reduce the perceived customer value.)",
    "Direct Selling (Description: Direct selling refers to a scenario whereby a company's products are not sold through intermediary channels, but are available directly from the manufacturer or service provider. In this way, the company skips the retail margin or any additional costs associated with the intermediates. These savings can be forwarded to the customer and a standardized sales experience established. Additionally, such close contact can improve customer relationships.)",
    "E-commerce (Description: Traditional products or services are delivered through online channels only, thus removing costs associated with running a physical branch infrastructure. Customers benefit from higher availability and convenience, while the company is able to integrate its sales and distribution with other internal processes.)",
    "Experience Selling (Description: The value of a product or service is increased with the customer experience offered with it. This opens the door for higher customer demand and commensurate increase in prices charged. This means that the customer experience must be adapted accordingly, e.g., by attuning promotion or shop fittings.)",
    "Flat Rate (Description: In this model, a single fixed fee for a product or service is charged, regardless of actual usage or time restrictions on it. The user benefits from a simple cost structure while the company benefits from a constant revenue stream.)",
    "Fractional Ownership (Description: Fractional ownership describes the sharing of a certain asset class amongst a group of owners. Typically, the asset is capital intensive but only required on an occasional basis. While the customer benefits from the rights as an owner, the entire capital does not have to be provided alone.)",
    "Franchising (Description: The franchisor owns the brand name, products, and corporate identity, and these are licensed to independent franchisees who carry the risk of local operations. Revenue is generated as part of the franchisees’ revenue and orders. The franchisees benefit from the usage of well known brands, know-how, and support.)",
    "Freemium (Description: The basic version of an offering is given away for free in the hope of eventually persuading the customers to pay for the premium version. The free offering is able to attract the highest volume of customers possible for the company. The generally smaller volume of paying ‘premium customers’ generate the revenue, which also cross-finances the free offering.)",
    "From Push-to-Pull (Description: This pattern describes the strategy of a company to decentralize and thus add flexibility to the company's processes in order to be more customer focused. To quickly and flexibly respond to new customer needs, any part of the value chain including production or even research and development can be affected.)",
    "Guaranteed Availability (Description: Within this model, the availability of a product or service is guaranteed, resulting in almost zero downtime. The customer can use the offering as required, which minimizes losses resulting from downtime. The company uses expertise and economies of scale to lower operation costs and achieve these availability levels.)",
    "Hidden Revenue (Description: The logic that the user is responsible for the income of the business is abandoned. Instead, the main source of revenue comes from a third party, which cross-finances whatever free or low-priced offering attracts the users. A very common case of this model is financing through advertisement, where attracted customers are of value to the advertisers who fund the offering. This concept facilitates the idea of 'separation between revenue and customer'.)",
    "Ingredient Branding (Description: Ingredient branding describes the specific selection of an ingredient, component, and brand originating from a specific supplier, which will be included in another product. This product is then additionally branded and advertised with the ingredient product, collectively adding value for the customer. This projects the positive brand associations and properties on the product, and can increase the attractiveness of the end product.)",
    "Integrator (Description: An integrator is in command of the bulk of the steps in a value-adding process. The control of all resources and capabilities in terms of value creation lies with the company. Efficiency gains, economies of scope, and lower dependencies from suppliers result in a decrease in costs and can increase the stability of value creation.)",
    "Layer Player (Description: A layer player is a specialized company limited to the provision of one value-adding step for different value chains. This step is typically offered within a variety of independent markets and industries. The company benefits from economies of scale and often produces more efficiently. Further, the established special expertise can result in a higher quality process.)",
    "Leverage Customer Data (Description: New value is created by collecting customer data and preparing it in beneficial ways for internal usage or interested third-parties. Revenues are generated by either selling this data directly to others or leveraging it for own purposes, i.e., to increase the effectiveness of advertising.)",
    "License (Description: Efforts are focused on developing intellectual property that can be licensed to other manufacturers. This model, therefore, relies not on the realization and utilization of knowledge in the form of products, but attempts to transform these intangible goods into money. This allows a company to focus on research and development. It also allows the provision of knowledge, which would otherwise be left unused and potentially be valuable to third parties.)",
    "Lock-in (Description: Customers are locked into a vendor's world of products and services. Using another vendor is impossible without incurring substantial switching costs, and thus protecting the company from losing customers. This lock-in is either generated by technological mechanisms or substantial interdependencies of products or services.)",
    "Long Tail (Description: Instead of concentrating on blockbusters, the main bulk of revenues is generated through a 'long tail' of niche products. Individually, these neither demand high volumes, nor allow for a high margin. If a vast variety of these products are offered in sufficient amounts, the profits from resultant small sales can add up to a significant amount.)",
    "Make More Of It (Description: Know-how and other available assets existing in the company are not only used to build own products, but also offered to other companies. Slack resources, therefore, can be used to create additional revenue besides those generated directly from the core value proposition of the company.)",
    "Mass Customization (Description: Customizing products through mass production once seemed to be an impossible endeavor. The approach of modular products and production systems has enabled the efficient individualization of products. As a consequence, individual customer needs can be met within mass production circumstances and at competitive prices.)",
    "No Frills (Description: Value creation focuses on what is necessary to deliver the core value proposition of a product or service, typically as basic as possible. Cost savings are shared with the customer, usually resulting in a customer base with lower purchasing power or purchasing willingness.)",
    "Open Business Model (Description: In open business models, collaboration with partners in the ecosystem becomes a central source of value creation. Companies pursuing an open business model actively search for novel ways of working together with suppliers, customers, or complementors to open and extend their business.)",
    "Open Source (Description: In software engineering, the source code of a software product is not kept proprietary, but is freely accessible for anyone. Generally, this could be applied to any technology details of any product. Others can contribute to the product, but also use it free as a sole user. Money is typically earned with services that are complimentary to the product, such as consulting and support.)",
    "Orchestrator (Description: Within this model, the company's focus is on the core competencies in the value chain. The other value chain segments are outsourced and actively coordinated. This allows the company to reduce costs and benefit from the suppliers' economies of scale. Furthermore, the focus on core competencies can increase performance.)",
    "Pay Per Use (Description: In this model, the actual usage of a service or product is metered. The customer pays on the basis of what he or she effectively consumes. The company is able to attract customers who wish to benefit from the additional flexibility, which might be priced higher.)",
    "Pay What You Want (Description: The buyer pays any desired amount for a given commodity, sometimes even zero. In some cases, a minimum floor price may be set, and/or a suggested price may be indicated as guidance for the buyer. The customer is allowed to influence the price, while the seller benefits from higher numbers of attracted customers, since individuals’ willingness to pay is met. Based on the existence of social norms and morals, this is only rarely exploited, which makes it suitable to attract new customers.)",
    "Peer-to-peer (Description: This model is based on a cooperation that specializes in mediating between individuals belonging to a homogeneous group. It is often abbreviated as P2P. The company offers a meeting point, i.e., an online database and communication service that connects these individuals (these could include offering personal objects for rent, providing certain products or services, or the sharing of information and experiences).)",
    "Performance-based Contracting (Description: A product's price is not based upon the physical value, but on the performance or valuable outcome it delivers in the form of a service. Performance-based contractors are often strongly integrated into the value creation process of their customers. Special expertise and economies of scale result in lower production and maintenance costs of a product, which can be forwarded to the customer. Extreme variants of this model are represented by different operation schemes in which the product remains the property of the company and is operated by it.)",
    "Razor And Blade (Description: The basic product is cheap or given away for free. The consumables that are needed to use or operate it, on the other hand, are expensive and sold at high margins. The initial product's price lowers customers’ barriers to purchase, while the subsequent recurring sales cross-finance it. Usually, these products are technologically bound to each other to further enhance this effect.)",
    "Rent Instead Of Buy (Description: The customer does not buy a product, but instead rents it. This lowers the capital typically needed to gain access to the product. The company itself benefits from higher profits on each product, as it is paid for the duration of the rental period. Both parties benefit from higher efficiency in product utilization as time of non-usage, which unnecessarily binds capital, is reduced on each product.)",
    "Revenue Sharing (Description: Revenue sharing refers to firms’ practice of sharing revenues with their stakeholders, such as complementors or even rivals. Thus, in this business model, advantageous properties are merged to create symbiotic effects in which additional profits are shared with partners participating in the extended value creation. One party is able to obtain a share of revenue from another that benefits from increased value for its customer base.)",
    "Reverse Engineering (Description: This pattern refers to obtaining a competitor's product, taking it apart, and using this information to produce a similar or compatible product. Because no huge investment in research or development is necessary, these products can be offered at a lower price than the original product.)",
    "Reverse Innovation (Description: Simple and inexpensive products, that were developed within and for emerging markets, are also sold in industrial countries. The term ‘reverse’ refers to the process by which new products are typically developed in industrial countries and then adapted to fit emerging market needs.)",
    "Robin Hood (Description: The same product or service is provided to ‘the rich’ at a much higher price than to ‘the poor’. Thus, the main bulk of profits are generated from the wealthy customer base. Serving ‘the poor’ is not profitable per se, but creates economies of scale, which other providers cannot achieve. Additionally, it has a positive effect on the company’s image.)",
    "Self-service (Description: A part of the value creation is transferred to the customer in exchange for a lower price of the service or product. This is particularly suited for process steps that add relatively little perceived value for the customer, but incur high costs. Customers benefit from efficiency and time savings, while putting in their own effort. This can also increase efficiency, since in some cases, the customer can execute a value-adding step more quickly and in a more target-oriented manner than the company.)",
    "Shop-in-shop (Description: Instead of opening new branches, a partner is chosen whose branches can profit from integrating the company's offerings in a way that imitates a small shop within another shop (a win-win situation). The hosting store can benefit from more attracted customers and is able to gain constant revenue from the hosted shop in the form of rent. The hosted company gains access to cheaper resources such as space, location, or workforce.)",
    "Solution Provider (Description: A full service provider offers total coverage of products and services in a particular domain, consolidated via a single point of contact. Special know-how is given to the customer in order to increase his or her efficiency and performance. By becoming a full service provider, a company can prevent revenue losses by extending their service and adding it to the product. Additionally, close contact with the customer allows great insight into customer habits and needs which can be used to improve the products and services.)",
    "Subscription (Description: The customer pays a regular fee, typically on a monthly or an annual basis, in order to gain access to a product or service. While customers mostly benefit from lower usage costs and general service availability, the company generates a more steady income stream.)",
    "Supermarket (Description: A company sells a large variety of readily available products and accessories under one roof. Generally, the assortment of products is large but the prices are kept low. More customers are attracted due to the great range on offer, while economies of scope yield advantages for the company.)",
    "Target The Poor (Description: The product or service offering does not target the premium customer, but rather, the customer positioned at the base of the pyramid. Customers with lower purchasing power benefit from affordable products. The company generates small profits with each product sold, but benefits from the higher sales numbers that usually come with the scale of the customer base.)",
    "Trash-to-cash (Description: Used products are collected and either sold in other parts of the world or transformed into new products. The profit scheme is essentially based on low-to-no purchase prices. Resource costs for the company are practically eliminated, whilst the supplier's waste disposal is either provided, or associated costs are reduced. This also addresses customers’ potential environmental awareness ideals.)",
    "Two-sided Market (Description: A two-sided market facilitates interactions between multiple interdependent groups of customers. The value of the platform increases as more groups or more individual members of each group are using it. The two sides usually come from disparate groups, e.g., businesses and private interest groups.)",
    "Ultimate Luxury (Description: This pattern describes the strategy of a company to focus on the upper side of society's pyramid. This allows a company to distinguish its products or services greatly from others. High standards of quality or exclusive privileges are the main focus to attract these kinds of customers. The necessary investments for these differentiations are met by the relatively high prices that can be achieved which usually allow for very high margins.)",
    "User Designed (Description: Within user manufacturing, a customer is both the manufacturer and the consumer. As an example, an online platform provides the customer with the necessary support in order to design and merchandise the product, e.g., product design software, manufacturing services, or an online shop to sell the product. Thus, the company only supports the customers in their undertakings and benefits from their creativity. The customer benefits from the potential to realize entrepreneurial ideas without having to provide the required infrastructure. Revenue is then generated as part of the actual sales.)",
    "Whitelabel (Description: A white label producer allows other companies to distribute its goods under their brands, so that it appears as if they are made by them. The same product or service is often sold by multiple marketers and under different brands. This way, various customer segments can be satisfied with the same product.)",
]

sustainable_business_models = result = [
    "Resource Efficiency and Productivity (Description: Improve resource efficiency and productivity through product and process redesign, remanufacturing, recycling, and other means. This overarching pattern aims to significantly enhance material and energy efficiency.)",
    "Sustainable Product Design (Description: Design products to reduce environmental impacts, such as energy, material and toxicity, across their life cycles. This modular pattern contributes to more sustainable production and consumption.)",
    "Green Supply Chain Management (Description:  Integrate environmental criteria into supply chain management to improve sustainable business performance. Helps 'green' the entire value chain.)",
    "Green Razor and Blade (if consumables are designed for efficiency) (Description: Sell a primary product for a low price and generate significant profits from complementary consumables, spare parts or services)",
    "Produce on Demand (can reduce overproduction waste) (Description: Produce products only when customer demand has been quantified to reduce overproduction, excess inventory and associated environmental impacts. Can be facilitated by virtual sales and pre-ordering)",
    "Upcycling (Description: Transform waste or unused products into new, higher-quality or more valuable products through creative reuse or refurbishment.)",
    "Industrial Symbiosis (Description: Collaborate with other companies to use each other's by-products, materials, energy, water or logistics infrastructure, reducing costs and environmental impact.)",
    "Product-Service Systems (Description: Combine physical products with services to deliver value. The focus shifts from selling products to providing functionality or outcomes, often leading to less resource-intensive solutions.)",
    "Functional Sales (Description: Offer the function or result of a product (e.g. lighting, printing, mobility) instead of the product itself. Incentivizes providers to reduce resource use and lifecycle costs.)",
    "Leasing/Sharing (Description: Enable customers to lease or share products, allowing multiple users to access the same physical resource, extending its utilization and reducing demand for new production.)",
    "Collaborative Consumption (Description: Facilitate peer-to-peer sharing, lending, renting or gifting of products, increasing resource utilization and reducing overall consumption.)",
    "Long Life (Description: Design products and services for durability, reparability and upgradeability to extend useful life and reduce waste.)",
    "Repair and Maintenance (Description: Provide services or tools to maintain and repair products, extending their useful life and minimizing resource consumption.)",
    "Spare Parts Supply (Description: Ensure continued availability of spare parts to support long-term use and repair of products.)",
    "Return and Resell (Description: Offer customers the option to return used products for resale, encouraging reuse and extending product lifecycles.)",
    "Refurbish and Remanufacture (Description: Rebuild or repair products to their original or improved condition for resale or reuse, conserving materials and energy.)",
    "Recycling and Material Recovery (Description: Recover valuable materials from used products and waste streams for reuse in production, reducing need for virgin resources.)",
    "Reverse Logistics (Description: Implement logistics systems for collecting and transporting used products, packaging, or materials back into the value chain.)",
    "Take-Back Management (Description: Establish programs for taking back products at end-of-life for reuse, recycling or safe disposal.)",
    "Modular Design (Description: Design products with interchangeable and replaceable components to simplify repair, upgrade, and recycling.)",
    "Design for Disassembly (Description: Create products that can be easily taken apart for repair, refurbishment or recycling.)",
    "Design for Recycling (Description: Select materials and design features to facilitate efficient recycling at end-of-life.)",
    "Closed-Loop Production (Description: Integrate recycled materials into production processes, creating circular material flows.)",
    "Cradle to Cradle (Description: Design products and systems that enable all materials to be perpetually reused in biological or technical cycles.)",
    "Biomimicry (Description: Emulate nature’s designs and processes to create efficient, sustainable solutions.)",
    "Sharing Platforms (Description: Create digital or physical platforms for sharing underutilized assets or products.)",
    "Product-as-a-Service (Description: Offer access to a product as a service, retaining ownership and incentivizing durability and lifecycle optimization.)",
    "Crowdfunding for Impact (Description: Use crowdfunding to finance sustainable products or services by mobilizing support from environmentally conscious communities.)",
    "Green Branding and Marketing (Description: Promote environmental benefits of products and practices to attract customers and differentiate from competitors.)",
    "Eco-Labelling (Description: Use third-party or certified labels to communicate environmental performance of products or services.)",
    "Transparency and Traceability (Description: Provide open, accessible information about the origin, production, and impact of products to build trust and accountability.)",
    "Behaviour Change Incentives (Description: Encourage customers to adopt more sustainable behaviors through incentives or gamification.)",
    "Energy Performance Contracting (Description: Deliver energy efficiency improvements and get paid from the resulting cost savings, reducing upfront cost for customers.)",
    "Green Financing (Description: Provide financial services that support sustainable business models, such as loans for energy efficiency or circular projects.)",
    "Microfinance for Sustainable Entrepreneurs (Description: Offer small-scale financial services to support sustainable livelihoods and small businesses in underserved communities.)",
    "Inclusive Business Models (Description: Integrate low-income populations into the value chain as suppliers, customers or distributors to create shared value.)",
    "Sufficiency (Description: Focus on meeting needs with less consumption by encouraging mindful use, repair, and longevity over frequent replacement.)",
    "Local Sourcing and Production (Description: Source materials and manufacture products locally to reduce transportation impacts and support local economies.)",
    "Eco-Tourism (Description: Offer travel experiences that are environmentally responsible and support conservation and local communities.)",
    "Digitalization for Efficiency (Description: Use digital technologies like IoT, AI, or data analytics to optimize resource use and reduce waste.)",
    "Blockchain for Transparency (Description: Apply blockchain technology to track materials, verify claims and improve supply chain transparency.)",
    "Product Footprint Analytics (Description: Use tools and data to measure and manage the environmental impacts of products across their life cycles.)",
    "Data-Driven Sustainability (Description: Collect and analyze data to improve sustainability performance and inform business decisions.)",
    "Platform Business Model for Circularity (Description: Build platforms that connect stakeholders in a circular economy, enabling resource sharing, reuse, and recycling.)",
]

scales = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
small_scales = [1, 2, 3]
big_scale = [i for i in range(1, 101)]

revenue_models = [
    "free of charge (Description: A strategy to attract users and build a community. Often referred to as freemium, basic data is free while premium data requires payment.)",
    "advertising (Description: Revenue is generated from advertisers, with a competitive advantage in gathering and evaluating information.)",
    "subscription (Description: Subscriptions can be free or fee-based, renewed periodically, with revenue driven by the number of users and their willingness to pay.)",
    "pay-per-use (Description: A price is charged per unit of data consumed, popular for API access.)",
    "transaction based model (Description: Consists of a transaction fee that is time or volume based, facilitating data transactions between stakeholders.)",
    "service based model (Description: Involves a service, connection, and membership fee, with revenue from value-adding services or platform usage.)",
    "licensing (Description: Data marketplaces provide standardized licensing models and regulations regarding data access and usage.)",
    "other (Description: This category includes unique or less common revenue streams not covered by the main types listed.)",
]

customer_possibilities = [
    "true (Description: There are already customer using the product.)",
    "false (Description: There are no customers using the product right now or no mentioning of this.)",
]

tier_possibilities = [
    "true (Description: The company offers a free demo, tier or trial to experience the product.)",
    "false (Description: The company does not offer the product for free (in any way) or no mentioning of this.)",
]

language_categories = [
    "elegant",
    "simple",
    "monotone",
    "vivid",
    "authentic",
    "emotional",
    "playfulness",
]

emotion_categories = [
    "angry",
    "fearful",
    "joyful",
    "surprising",
    "disgusting",
    "contempting",
    "sad",
    "curious",
    "dystopian",
    "hopeful",
]

color_temperature_categories = [
    "warm (Description: The colors used on the website are warm (e.g., red, orange, yellow).)",
    "cold (Description: The colors used on the website are cold (e.g., blue, white, green))",
]

text_to_space_ratio_categories = ["high", "medium", "low"]

balance_categories = [
    "symmetrically (Description: The Layout of the webpage is divided by a vertical or horizontal mirror axis.)",
    "asymmetrically (Description: The website does not mirror left and right or top and bottom but places objects (e.g., images) in a seemingly random way while still feeling balanced.)",
    "not balanced (Description: The layout of the website does not follow any of those categories.)",
]

feature_categories_mapping = {
    "has_already_customers": {
        "type": FeatureType.CATEGORICAL,
        "value": customer_possibilities,
    },
    "has_free_tier": {
        "type": FeatureType.CATEGORICAL,
        "value": tier_possibilities,
    },
    "employee_count": {"type": FeatureType.NUMERIC, "value": None},
    "number_of_founders": {"type": FeatureType.NUMERIC, "value": None},
    "product_category": {"type": FeatureType.CATEGORICAL, "value": product_categories},
    "industry": {"type": FeatureType.CATEGORICAL, "value": industries},
    "locations": {
        "type": FeatureType.LIST,
        "value": "Which locations is the venture operating in? Only name the cities and return them as a list where all entries are separated by ; and not any other character.",
    },
    "cb_industry": {"type": FeatureType.CATEGORICAL, "value": cb_industries},
    "cb_company_type": {"type": FeatureType.CATEGORICAL, "value": cb_company_type},
    "short_summary": {
        "type": FeatureType.TEXT,
        "value": "Give exactly 3 sentences that describe the company.",
    },
    "problem": {
        "type": FeatureType.TEXT,
        "value": "Shortly describe the problem the venture is tackling in a maximum of 1 sentence.",
    },
    "solution": {
        "type": FeatureType.TEXT,
        "value": "Shortly describe the solution the venture is tackling in a maximum of 1 sentence. Add also one sentence describing all the product features.",
    },
    "advise_for_success": {
        "type": FeatureType.TEXT,
        "value": "Shortly provide advise for success of the venture in a maximum of 2 sentences.",
    },
    "product_features": {
        "type": FeatureType.LIST,
        "value": "Give maximum 5 features of the product the venture offers. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "name": {
        "type": FeatureType.TEXT,
        "value": "What is the name of the venture you are currently looking at? Please only return the company name.",
    },
    "funding_stage": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "Seed (Description: Early funding stage where investors provide initial capital to help start a company, often used for product development and market research.)",
            "Early Stage Venture (Description: Funding stage where a company has a product or service and seeks investment to scale operations, typically involving Series A or B rounds.)"
            "Late Stage Venture (Description: Funding stage where a company is more established, generating revenue, and seeks larger investments to expand further or prepare for an IPO.)",
        ],
    },
    "website": {
        "type": FeatureType.TEXT,
        "value": "What is the URL of the startup's website? Please only return the URL.",
    },
}

prediction_categories_mapping = {
    "innovativeness": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": small_scales,
        "weight": 1,
        "explanation": "The degree to which the startup introduces new and creative solutions or ideas.",
    },
    "scalability": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": small_scales,
        "weight": 1,
        "explanation": "The potential of the startup to grow and expand its operations and market reach efficiently.",
    },
    "competition_intensity": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": small_scales,
        "weight": -0.5,
        "explanation": "The level of competition the startup faces within its industry or market segment.",
    },
    "feasibility": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": small_scales,
        "weight": 1,
        "explanation": "The practicality and achievability of the startup’s business model and plans.",
    },
    "environmental_sustainability": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": small_scales,
        "weight": 1,
        "explanation": "The extent to which the startup’s operations and products are environmentally friendly and sustainable.",
    },
    "desirability": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": small_scales,
        "weight": 1,
        "explanation": "The attractiveness and appeal of the startup’s product or service to its target customers.",
    },
    "viability": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": small_scales,
        "weight": 1,
        "explanation": "The long-term profitability and financial sustainability of the startup.",
    },
    "success_score_llm": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": big_scale,
        "explanation": "An overall assessment of the startup’s potential for success based on various evaluated factors.",
    },
    "success_score_ml": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": big_scale,
        "explanation": "",
    },
    "success_score_calculated": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "value": small_scales,
        "explanation": "",
    },
    "problem_solution_fit_score": {
        "type": FeatureType.NUMERIC_SCALE_EXPLAINED,
        "explanation": "An overall assessment of the startup's product-solution fit based on the problem, the proposed solution and features and the other available features.",
        "value": small_scales,
    },
    "archetype": {
        "type": FeatureType.CATEGORICAL_EXPLAINED,
        "value": archetypes,
        "explanation": "The archetype of the startup based on its business model, product, and market approach.",
    },
    "product_hype_cycle_category": {
        "type": FeatureType.CATEGORICAL_EXPLAINED,
        "value": hype_cycle_categories,
        "explanation": "The stage of the product in the hype cycle, indicating its maturity and market adoption level.",
    },
    "sales_model": {
        "type": FeatureType.CATEGORICAL_EXPLAINED,
        "value": sales_models,
        "explanation": "The sales model used by the startup, indicating how it approaches selling its products or services.",
    },
    "harvard_business_model": {
        "type": FeatureType.CATEGORICAL_EXPLAINED,
        "value": harvard_business_models,
        "explanation": "The business model framework used by the startup, based on the Harvard Business School model.",
    },
    "revenue_model": {
        "type": FeatureType.CATEGORICAL_EXPLAINED,
        "value": revenue_models,
        "explanation": "The primary revenue model of the startup, indicating how it generates income.",
    },
    "st_gallen_business_model": {
        "type": FeatureType.CATEGORICAL_EXPLAINED,
        "value": st_gallen_business_models,
        "explanation": "The business model framework used by the startup, based on the St. Gallen Business Model Navigator.",
    },
    "sustainable_business_model": {
        "type": FeatureType.CATEGORICAL_EXPLAINED,
        "value": sustainable_business_models,
        "explanation": "The sustainable business model adopted by the startup, indicating its commitment to sustainability and environmental responsibility.",
    },
    "similar_companies": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "Give 5 companies that are similar to the one described, meaning that they could be direct competitors. However, do not make up companies. If you cannot find enough companies that are direct competitors, still try to find similar companies, e.g. from the same sector or which are using similar technology. Return them as a list where all entries are separated by ; and not any other character.",
        "explanation": "A list of competitor companies that are similar to the one described, providing context for comparison and analysis.",
    },
    "similar_companies_urls": {
        "type": FeatureType.LIST,
        "value": "Give 5 URLs of the companies that are similar to the one described. If you are not sure or do not know the URL, return a None for that specific company. If you have information that the company closed down, also return None. Return them in the same order as you did in similar_companies. Return them as a list where all entries are separated by ; and not any other character.",
    },
}

business_model_canvas_mapping = {
    "key_partners": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "List the key partners of the startup in terms of the Business Model Canvas framework. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "key_activities": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "List the key activities of the startup in terms of the Business Model Canvas framework. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "key_resources": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "List the key resources of the startup in terms of the Business Model Canvas framework. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "value_propositions": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "Describe the value propositions of the startup in terms of the Business Model Canvas framework with multiple sentence entries. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "customer_relationships": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "List the customer relationships of the startup in terms of the Business Model Canvas framework. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "channels": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "List the channels of the startup in terms of the Business Model Canvas framework. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "customer_segments": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "List the customer segments of the startup in terms of the Business Model Canvas framework. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "cost_structure": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "Describe the cost structure of the startup in terms of the Business Model Canvas framework with multiple sentence entries. Return them as a list where all entries are separated by ; and not any other character.",
    },
    "revenue_streams": {
        "type": FeatureType.LIST_EXPLAINED,
        "value": "Describe the revenue streams of the startup in terms of the Business Model Canvas framework. Return them as a list where all entries are separated by ; and not any other character.",
    },
}

sentiment_categories_mapping = {
    "language_used": {
        "type": FeatureType.CATEGORICAL_LIST,
        "value": language_categories,
    },
    "emotions": {"type": FeatureType.CATEGORICAL_LIST, "value": emotion_categories},
}

visual_categories_mapping = {
    "navigation_bar_present": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: There is a navigation bar or menu on the website.)",
            "false (Description: There is no navigation bar or menu on the website)",
        ],
    },
    "search_bar_present": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: There is a search bar on the website.)",
            "false (Description: There is no search bar on the website)",
        ],
    },
    "branding_present": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: There are logos/branding on the website.)",
            "false (Description: There are NO logos/branding on the website.)",
        ],
    },
    "is_grammatically_correct": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: There are no typos or grammar mistakes in the text.)",
            "false (Description: There ARE typos or grammar mistakes in the text.)",
        ],
    },
    "colors_on_website": {
        "type": FeatureType.LIST,
        "value": "Which colors are most prominent on the website? Only name the colors and return them as a list where all entries are separated by ; and not any other character.",
    },
    "color_temperature": {
        "type": FeatureType.CATEGORICAL,
        "value": color_temperature_categories,
    },
    "is_visual_overload": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: The website is visually overloaded. There are too many elements, disturbing the visitor.)",
            "false (Description: The website has a rather clear and simple design.)",
        ],
    },
    "has_contrasting_colors": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: The website uses contrasting colors (e.g., blue and orange))",
            "false (Description: The website does not use contrasting colors.)",
        ],
    },
    "number_of_images": {"type": FeatureType.NUMERIC, "value": None},
    "number_of_different_fonts_used": {"type": FeatureType.NUMERIC, "value": None},
    "text_to_space_ratio": {
        "type": FeatureType.CATEGORICAL,
        "value": text_to_space_ratio_categories,
    },
    "follows_golden_ratio": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: The arrangement of elements follows the golden ratio used in design.)",
            "false (Description: The arrangement of elements DOES NOT follow the golden ratio used in design.)",
        ],
    },
    "follows_rule_of_thirds": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: The arrangement of elements follows the rule of thirds used in design.)",
            "false (Description: The arrangement of elements DOES NOT follow the rule of thirds used in design.)",
        ],
    },
    "balance": {
        "type": FeatureType.CATEGORICAL,
        "value": balance_categories,
    },
    "emphasizes_call_to_action": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: The layout and colors/color contrasts used on the website emphasize the call to actions (e.g., the buy now button is very big).)",
            "false (Description: The layout and colors/color contrasts do not directly emphasise call to actions.)",
        ],
    },
}

playful_feature_mapping = {
    "founders_ex_big_3": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: One of the founders previously worked in one of the big three consulting (McKinsey & Company, Boston Consulting Group, and Bain & Company.))",
            "false (Description: No founder did work in one of the big three consulting companies or no mentioning of this.)",
        ],
    },
    "founders_ex_faang": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: One of the founders previously worked in one of the FAANG companies (Meta/Facebook, Amazon, Apple, Netflix, Alphabet/Google).)",
            "false (Description: No founder did work in one of the FAANG companies or no mentioning of this.)",
        ],
    },
    "founders_ex_elite_college": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: One of the founders is an student/alumni of an elite college like Harvard, Oxford, Standford, MIT, ...)",
            "false (Description: No founder is an student/alumni of an elite college or no mentioning of this.)",
        ],
    },
    "top_vc_investors_namedrop": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: The venture mentions at least one top investors backing them.)",
            "false (Description: There is no mentioning of top investors backing the venture.)",
        ],
    },
    "current_user_base": {"type": FeatureType.NUMERIC, "value": None},
    "fortune500_namedrop": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "true (Description: There is a mention of at least one of the Fortune 500 companies as customer.)",
            "false (Description: There is no mentioning of a Fortune 500 company as customer.)",
        ],
    },
    "buzzword_bingo_count": {
        "type": FeatureType.NUMERIC,
        "value": "Count the buzz words used (e.g., Generative AI, Quantum Computing, Sustainability, ESG, Edge Computing, ...). ",
    },
    "corporate_jargon_count": {
        "type": FeatureType.NUMERIC,
        "value": "Count how many times they use corporate jargon (e.g., Synergy, Circle Back, Low-Hanging Fruit, Paradigm Shift, Value-Add, Think Outside the Box, ...) ",
    },
    "call_to_action_count": {
        "type": FeatureType.NUMERIC,
        "value": "Count how many times they use a call to action ",
    },
    "stock_images_count": {
        "type": FeatureType.NUMERIC,
        "value": "Count how many times they use stock or cliche images ",
    },
    "slide_title_excitement_count": {
        "type": FeatureType.NUMERIC,
        "value": "Count how many slide titles are questions, exclamations, or commands ",
    },
    "logo_soup_count": {
        "type": FeatureType.NUMERIC,
        "value": "Count how many distinct logos are used ",
    },
    "next_big_thing_counter": {
        "type": FeatureType.NUMERIC,
        "value": "Count how many times they compare themselves to Google, Uber, etc., and/or claim that they are the next big thing ",
    },
}

ten_blocks = [
    "Overview",
    "Opportunity",
    "Problem",
    "Solution",
    "Traction",
    "Customer/Market",
    "Competition",
    "Business Model",
    "Team",
    "Use of Funds",
]

sequoia_blocks = [
    "Company purpose",
    "Problem",
    "Solution",
    "Why now?",
    "Market potential",
    "Competition/alternatives",
    "Business model",
    "Team",
    "Financials",
    "Vision",
]

summary_slide_possibilities = [
    f"true (Description: The pitch deck contains a summary slide in the beginning, summarizing the pitch)",
    f"false (Description: The pitch deck does not contain a summary slide in the beginning, summarizing the pitch)",
]

full_sentence_headings_possibilities = [
    f"true (Description: The pitch deck generally uses headings formulated as full sentences)",
    f"false (Description: The pitch deck generally does not use headings formulated as full sentences)",
]

company_logo_used_possibilities = [
    f"true (Description: The pitch deck uses an own company logo)",
    f"false (Description: The pitch deck does not use an own company logo)",
]

three_color_palette_possibilities = [
    f"true (Description: The pitch deck uses a clear three color palette)",
    f"false (Description: The pitch deck does not use a clear three color palette)",
]

# https://blog.hubspot.com/marketing/color-theory-design#what-are-the-seven-types-of-color-schemes
color_schemes = [
    "monochromatic (Description: Uses variations in lightness and saturation of a single color to create a cohesive and elegant look)",
    "analogous (Description: Combines colors that are next to each other on the color wheel, creating a harmonious and serene palette)",
    "complementary (Description: Uses colors opposite each other on the color wheel, creating a high-contrast, vibrant look)",
    "split-complementary (Description: Includes a base color and two colors adjacent to its complementary color, providing contrast with less tension)",
    "triadic (Description: Utilizes three colors evenly spaced around the color wheel, offering a balanced yet dynamic color scheme)",
    "tetradic (Description: Uses four colors arranged into two complementary pairs, offering plenty of contrast and rich color diversity)",
    "square (Description: Similar to the tetradic scheme but with all four colors spaced evenly around the color wheel, providing balanced contrast and variety)",
    "other (Description: This category includes unique or less common color schemes not covered by the main types listed.)",
]

contrast_possibilites = [
    "high (Description: Very distinct differences between the lightest and darkest parts of the image. Sharp edges, clear delineation between objects, and vibrant colors.)",
    "medium (Description: Moderate differences between light and dark areas. Edges and objects are distinguishable but not as starkly as in high contrast images. Colors are noticeable but not overly vivid)",
    "low (Description: Subtle differences between light and dark areas. Edges and objects blend into one another, creating a softer, more uniform appearance. Colors are muted and close in tone)",
]

heading_possibilites = [
    f"true (Description: The pitch deck uses headings)",
    f"false (Description: The pitch deck does not use headings)",
]

grid_possibilites = [
    f"true (Description: The pitch deck uses as grid layout)",
    f"false (Description: The pitch deck does not use a grid layout)",
]

font_size_possibilites = [
    "small",
    "medium",
    "large",
]

font_size_consistent_possibilites = [
    f"true (Description: The pitch deck uses overall rather consistent font sizes)",
    f"false (Description: The pitch deck does not use overall rather consistent font sizes)",
]

font_choice_possibilites = [
    f"true (Description: The pitch deck uses one dedicated font for the body and one font for headings/highlights)",
    f"false (Description: The pitch deck does not use one dedicated font for the body and one font for headings/highlights)",
]

no_stock_images_possibilites = [
    f"true (Description: The pitch deck does not use stock images)",
    f"false (Description: The pitch deck uses stock images)",
]

pitch_soft_categories_mapping = {
    "agenda_points": {
        "type": FeatureType.CATEGORICAL_LIST,
        "value": "Identify the high-level headings (agenda points) in the pitch deck. Return each heading (agenda point), even if it appears more than once. Return them as a list where all entries are separated by ; and not any other character, and in English, maintaining the original order. Ensure only high-level agenda points are included.",
    },
    "ten_building_blocks": {
        "type": FeatureType.CATEGORICAL_LIST,
        "value": f"Given the agenda points from this list: {str(ten_blocks)}, please identify the respective points covered in the shown pitch deck. Only name the covered points and return them as a list where all entries are separated by ; and not any other character.",
    },
    "sequoia_blocks": {
        "type": FeatureType.CATEGORICAL_LIST,
        "value": f"Given the agenda points from Sequoia: {str(sequoia_blocks)}, please identify the respective points covered in the shown pitch deck. Only name the covered Sequoia points and return them as a list where all entries are separated by ; and not any other character.",
    },
    "summary_slide": {
        "type": FeatureType.CATEGORICAL,
        "value": summary_slide_possibilities,
    },
    "full_sentence_headings": {
        "type": FeatureType.CATEGORICAL,
        "value": full_sentence_headings_possibilities,
    },
    "company_logo_used": {
        "type": FeatureType.CATEGORICAL,
        "value": company_logo_used_possibilities,
    },
    "colors_used": {
        "type": FeatureType.CATEGORICAL_LIST,
        "value": "Which colors are used in the pitch deck? Only name the colors and return them as a list where all entries are separated by ; and not any other character. Order them by usage descending.",
    },
    "three_color_palette": {
        "type": FeatureType.CATEGORICAL,
        "value": three_color_palette_possibilities,
    },
    "color_scheme": {"type": FeatureType.CATEGORICAL, "value": color_schemes},
    "contrast": {"type": FeatureType.CATEGORICAL, "value": contrast_possibilites},
    "heading_included": {
        "type": FeatureType.CATEGORICAL,
        "value": heading_possibilites,
    },
    "grid_layout": {"type": FeatureType.CATEGORICAL, "value": grid_possibilites},
    "font_size_headings": {
        "type": FeatureType.CATEGORICAL,
        "value": font_size_possibilites,
    },
    "font_size_body": {
        "type": FeatureType.CATEGORICAL,
        "value": font_size_possibilites,
    },
    "font_size_consistent": {
        "type": FeatureType.CATEGORICAL,
        "value": font_size_consistent_possibilites,
    },
    "font_for_body_for_highlights": {
        "type": FeatureType.CATEGORICAL,
        "value": font_choice_possibilites,
    },
    "no_stock_images": {
        "type": FeatureType.CATEGORICAL,
        "value": no_stock_images_possibilites,
    },
    "count_of_visuals_used": {
        "type": FeatureType.NUMERIC,
        "value": "how many stock images are used? ",
    },
    "overall_visual_appeal": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "poorly designed",
            "below average",
            "average",
            "moderately attractive",
            "highly attractive",
        ],
    },
    "overall_convincingness": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "highly convincing",
            "moderately convincing",
            "average",
            "less convincing",
            "not convincing",
        ],
    },
    "overall_venture_evaluation": {
        "type": FeatureType.CATEGORICAL,
        "value": [
            "exceptional potential",
            "high potential",
            "moderate potential",
            "low potential",
            "very low potential",
        ],
    },
}
