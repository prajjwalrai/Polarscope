"""
Outreach views — explore polar science topics and article pages.
"""
import math
from django.shortcuts import render
from django.http import Http404
from database.repositories.content import ArticleRepository, CategoryRepository, ResourceRepository
from database.repositories.base import to_object_id
from accounts.decorators import login_required
import logging

logger = logging.getLogger('polar')

# Define topics with metadata
TOPICS = [
    {
        'slug': 'arctic-research',
        'name': 'Arctic Research',
        'icon': 'compass',
        'image': 'images/topic-arctic-research.jpg',
        'resources_count': '420+ resources',
        'disciplines': ['all', 'oceans-ice', 'earth-climate'],
        'description': 'Exploring the Arctic region — sea ice dynamics, permafrost studies, indigenous communities, and circumpolar ecosystems.',
    },
    {
        'slug': 'antarctic-research',
        'name': 'Antarctic Research',
        'icon': 'mountain',
        'image': 'images/topic-antarctic-research.jpg',
        'resources_count': '380+ resources',
        'disciplines': ['all', 'expeditions', 'earth-climate'],
        'description': 'Scientific investigation of the Antarctic continent — ice sheet monitoring, subglacial lakes, and international research stations.',
    },
    {
        'slug': 'climate-science',
        'name': 'Climate Science',
        'icon': 'thermometer',
        'image': 'images/topic-climate-science.jpg',
        'resources_count': '380+ resources',
        'disciplines': ['all', 'earth-climate'],
        'description': 'Understanding climate change through polar ice records, temperature trends, carbon cycles, and climate modelling.',
    },
    {
        'slug': 'glaciology',
        'name': 'Glaciology',
        'icon': 'snowflake',
        'image': 'images/topic-glaciology.jpg',
        'resources_count': '310+ resources',
        'disciplines': ['all', 'oceans-ice', 'earth-climate'],
        'description': 'The study of glaciers and ice sheets — formation, movement, mass balance, and their role in sea level change.',
    },
    {
        'slug': 'polar-oceans',
        'name': 'Polar Oceans',
        'icon': 'waves',
        'image': 'images/topic-polar-oceans.jpg',
        'resources_count': '460+ resources',
        'disciplines': ['all', 'oceans-ice'],
        'description': 'Oceanographic research in polar waters — thermohaline circulation, sea ice interactions, marine chemistry, and deep-water formation.',
    },
    {
        'slug': 'polar-wildlife',
        'name': 'Polar Wildlife',
        'icon': 'paw-print',
        'image': 'images/topic-polar-wildlife.jpg',
        'resources_count': '290+ resources',
        'disciplines': ['all', 'ecosystems'],
        'description': 'Ecology of polar species — population dynamics, adaptation, conservation, and the impact of environmental change.',
    },
    {
        'slug': 'atmospheric-science',
        'name': 'Atmospheric Science',
        'icon': 'cloud-sun',
        'image': 'images/topic-atmospheric-science.jpg',
        'resources_count': '270+ resources',
        'disciplines': ['all', 'atmosphere', 'earth-climate'],
        'description': 'Polar atmospheric research — ozone monitoring, aerosol studies, weather patterns, and atmospheric chemistry.',
    },
    {
        'slug': 'scientific-expeditions',
        'name': 'Scientific Expeditions',
        'icon': 'flag',
        'image': 'images/topic-expeditions.jpg',
        'resources_count': '180+ resources',
        'disciplines': ['all', 'expeditions'],
        'description': 'Field expeditions and research campaigns — logistics, methodologies, historical expeditions, and modern field science.',
    },
]

TOPIC_MAP = {t['slug']: t for t in TOPICS}

# Rich domain configurations for all 8 Polar Research Domains
TOPIC_CONFIGS = {
    'arctic-research': {
        'slug': 'arctic-research',
        'name': 'Arctic Research',
        'title_prefix': 'Arctic',
        'title_highlight': 'Research',
        'hero_desc': 'A comprehensive look at scientific research, natural systems, and ongoing exploration in the Arctic region.',
        'hero_image': 'images/topic-arctic-research.jpg',
        'about_heading': 'About Arctic Research',
        'about_text': 'Arctic Research is the scientific study of the Arctic region—its climate, ice, land, oceans, ecosystems, and the rapid changes occurring due to global warming. It helps us understand how the Arctic works, monitor environmental changes, and predict their impact on the planet\'s climate, sea levels, and biodiversity.',
        'glance_metrics': [
            {'icon': 'temp', 'val': '–40°C to 10°C', 'lbl': 'Typical temperature'},
            {'icon': 'sun', 'val': '24 Hours', 'lbl': 'Daylight in summer'},
            {'icon': 'layers', 'val': '~14.5 Million km²', 'lbl': 'Arctic region area'},
            {'icon': 'trend', 'val': '~4× Faster', 'lbl': 'Warming than global average'},
        ],
        'major_areas': [
            {'icon': 'snowflake', 'badge': 'blue', 'title': 'Sea Ice Studies', 'desc': 'Ice formation, melting, thickness, and seasonal changes.'},
            {'icon': 'layers', 'badge': 'purple', 'title': 'Permafrost', 'desc': 'Frozen ground, its thawing, and release of greenhouse gases like methane.'},
            {'icon': 'leaf', 'badge': 'green', 'title': 'Polar Ecosystems', 'desc': 'Arctic wildlife, biodiversity, and how species adapt to extreme cold.'},
            {'icon': 'mountain', 'badge': 'blue', 'title': 'Field Exploration', 'desc': 'Research stations, expeditions, and on-ground observations in the Arctic.'},
        ],
        'matters_title_prefix': 'Why Arctic',
        'matters_title_highlight': 'Research Matters?',
        'matters_desc': 'The Arctic is changing faster than any other region on Earth. Research here is crucial for understanding climate change, rising sea levels, shifting weather patterns, and its global impact on ecosystems and human life.',
        'matters_pillars': [
            {'icon': 'cloud', 'line1': 'Climate', 'line2': 'Regulation'},
            {'icon': 'waves', 'line1': 'Sea-Level', 'line2': 'Changes'},
            {'icon': 'leaf', 'line1': 'Biodiversity', 'line2': 'Protection'},
        ],
        'cta_title': 'Explore Arctic Research Resources',
        'cta_desc': 'Access research papers, datasets, reports, and scientific publications focused on the Arctic region.',
        'cta_query': 'arctic',
    },
    'antarctic-research': {
        'slug': 'antarctic-research',
        'name': 'Antarctic Research',
        'title_prefix': 'Antarctic',
        'title_highlight': 'Research',
        'hero_desc': 'Scientific investigation of the southernmost continent — continental ice sheets, subglacial lakes, and international research outposts.',
        'hero_image': 'images/topic-antarctic-research.jpg',
        'about_heading': 'About Antarctic Research',
        'about_text': 'Antarctic Research focuses on Earth\'s most isolated and coldest continent. Governed by the international Antarctic Treaty as a preserve for peace and science, research here reveals Earth\'s geological past, monitors monumental ice sheets containing 90% of global ice, and provides a pristine baseline for cosmic observation and environmental monitoring.',
        'glance_metrics': [
            {'icon': 'temp', 'val': '–89.2°C Record', 'lbl': 'Lowest surface temperature'},
            {'icon': 'layers', 'val': '~14.2 Million km²', 'lbl': 'Total continental area'},
            {'icon': 'ice', 'val': '~90% Global Ice', 'lbl': 'Planetary freshwater store'},
            {'icon': 'mountain', 'val': '80+ Active Outposts', 'lbl': 'Permanent research stations'},
        ],
        'major_areas': [
            {'icon': 'snowflake', 'badge': 'blue', 'title': 'Ice Sheet Dynamics', 'desc': 'East and West Antarctic ice sheet velocity, grounding line retreat, and stability.'},
            {'icon': 'layers', 'badge': 'purple', 'title': 'Subglacial Hydrology', 'desc': 'Deep hidden lakes like Lake Vostok and interconnected sub-ice drainage systems.'},
            {'icon': 'telescope', 'badge': 'blue', 'title': 'Extreme Astrophysics', 'desc': 'South Pole neutrino observatories, cosmic microwave background, and clear dry skies.'},
            {'icon': 'leaf', 'badge': 'green', 'title': 'Polar Ecology', 'desc': 'Adaptations of emperor penguins, Weddell seals, and cold-adapted microbial ecosystems.'},
        ],
        'matters_title_prefix': 'Why Antarctic',
        'matters_title_highlight': 'Research Matters?',
        'matters_desc': 'Antarctica holds enough ice to raise global sea levels by nearly 60 meters. Understanding its stability is essential for coastal defense worldwide, while its undisturbed strata offer an unparalleled record of atmospheric evolution over millions of years.',
        'matters_pillars': [
            {'icon': 'waves', 'line1': 'Sea-Level', 'line2': 'Defense'},
            {'icon': 'cloud', 'line1': 'Paleoclimate', 'line2': 'Records'},
            {'icon': 'telescope', 'line1': 'Cosmic', 'line2': 'Observation'},
        ],
        'cta_title': 'Explore Antarctic Research Resources',
        'cta_desc': 'Access observational datasets, ice sheet altimetry records, expedition logs, and peer-reviewed Antarctic studies.',
        'cta_query': 'antarctic',
    },
    'climate-science': {
        'slug': 'climate-science',
        'name': 'Climate Science',
        'title_prefix': 'Climate',
        'title_highlight': 'Science',
        'hero_desc': 'Deciphering planetary climate mechanisms through polar ice records, atmospheric carbon cycles, radiative forcing, and predictive Earth system modeling.',
        'hero_image': 'images/topic-climate-science.jpg',
        'about_heading': 'About Climate Science',
        'about_text': 'Climate Science in polar regions provides the definitive foundation for understanding global warming. Because polar regions exhibit amplified sensitivity to greenhouse forcing, ice cores drilled kilometers deep into the cryosphere capture ancient atmosphere samples spanning 800,000 years, helping scientists quantify feedback loops and project future planetary trajectories.',
        'glance_metrics': [
            {'icon': 'cloud', 'val': '420+ ppm CO₂', 'lbl': 'Atmospheric concentration'},
            {'icon': 'layers', 'val': '800,000+ Years', 'lbl': 'Ice core greenhouse record'},
            {'icon': 'temp', 'val': '+1.2°C Anomaly', 'lbl': 'Global temperature rise'},
            {'icon': 'trend', 'val': '~3.3 mm/year', 'lbl': 'Global sea-level rise rate'},
        ],
        'major_areas': [
            {'icon': 'layers', 'badge': 'purple', 'title': 'Ice Core Paleoclimatology', 'desc': 'Trapped bubble gas extraction, stable isotope ratios, and volcanic ash markers.'},
            {'icon': 'cloud', 'badge': 'blue', 'title': 'Carbon & Methane Feedback', 'desc': 'Permafrost thaw release and marine hydrate destabilization mechanics.'},
            {'icon': 'compass', 'badge': 'blue', 'title': 'Earth System Projections', 'desc': 'Coupled ocean-atmosphere-cryosphere global circulation simulations.'},
            {'icon': 'sun', 'badge': 'green', 'title': 'Radiative Albedo Forcing', 'desc': 'Snow-ice reflectivity feedback amplifying regional heat absorption.'},
        ],
        'matters_title_prefix': 'Why Climate',
        'matters_title_highlight': 'Science Matters?',
        'matters_desc': 'Polar regions act as Earth\'s central cooling radiators. Tracking their accelerating transformation provides early-warning telemetry essential for international climate agreements, national infrastructure resilience, and ecological preservation.',
        'matters_pillars': [
            {'icon': 'trend', 'line1': 'Early', 'line2': 'Warning'},
            {'icon': 'shield', 'line1': 'Policy', 'line2': 'Guidance'},
            {'icon': 'globe', 'line1': 'Planetary', 'line2': 'Balance'},
        ],
        'cta_title': 'Explore Climate Science Resources',
        'cta_desc': 'Examine greenhouse gas trajectories, paleoclimate datasets, temperature time-series, and peer-reviewed climate literature.',
        'cta_query': 'climate',
    },
    'glaciology': {
        'slug': 'glaciology',
        'name': 'Glaciology',
        'title_prefix': 'Glacier & Ice',
        'title_highlight': 'Glaciology',
        'hero_desc': 'The physics, mechanics, and evolution of glaciers, ice sheets, and frozen waterways shaping planetary hydrology and landscape morphology.',
        'hero_image': 'images/topic-glaciology.jpg',
        'about_heading': 'About Glaciology',
        'about_text': 'Glaciology investigates the creation, movement, thermodynamics, and mass balance of ice formations worldwide. From alpine valley glaciers to kilometer-thick polar ice sheets, glaciologists utilize radar sounding, satellite gravimetry, and numerical ice-flow models to predict how ice responds to oceanic warming and atmospheric thermal stress.',
        'glance_metrics': [
            {'icon': 'ice', 'val': '200,000+ Glaciers', 'lbl': 'Cataloged worldwide'},
            {'icon': 'layers', 'val': '~2.16 km Depth', 'lbl': 'Mean continental ice thickness'},
            {'icon': 'trend', 'val': '~270 Gt/year', 'lbl': 'Greenland annual mass loss'},
            {'icon': 'waves', 'val': '~65 Meters', 'lbl': 'Total sea level equivalent'},
        ],
        'major_areas': [
            {'icon': 'snowflake', 'badge': 'blue', 'title': 'Iceberg Calving Mechanics', 'desc': 'Tidewater fracture propagation, melange pressure, and terminus retreat.'},
            {'icon': 'trend', 'badge': 'green', 'title': 'Mass Balance Telemetry', 'desc': 'GRACE satellite gravimetry, laser altimetry, and surface accumulation.'},
            {'icon': 'waves', 'badge': 'blue', 'title': 'Subglacial Hydrology', 'desc': 'Basal sliding hydrology, sediment deformation, and geothermal heat flux.'},
            {'icon': 'layers', 'badge': 'purple', 'title': 'Structural Cryodynamics', 'desc': 'Crevasse field propagation, strain tensor analysis, and ice shelf buttressing.'},
        ],
        'matters_title_prefix': 'Why Glaciological',
        'matters_title_highlight': 'Research Matters?',
        'matters_desc': 'Billions of people depend on seasonal glacial meltwater for drinking, agriculture, and hydroelectric power. Simultaneously, the destabilization of marine ice sheets poses unprecedented risks to coastal populations and marine commerce globally.',
        'matters_pillars': [
            {'icon': 'waves', 'line1': 'Freshwater', 'line2': 'Security'},
            {'icon': 'shield', 'line1': 'Coastal', 'line2': 'Protection'},
            {'icon': 'mountain', 'line1': 'Cryosphere', 'line2': 'Telemetry'},
        ],
        'cta_title': 'Explore Glaciology Resources',
        'cta_desc': 'Access glacier velocity maps, surface mass balance datasets, ice radar surveys, and glaciological reports.',
        'cta_query': 'glaciology',
    },
    'polar-oceans': {
        'slug': 'polar-oceans',
        'name': 'Polar Oceans',
        'title_prefix': 'Polar',
        'title_highlight': 'Oceans',
        'hero_desc': 'Physical oceanography and marine chemistry in the Arctic Ocean and Southern Ocean — driving thermohaline circulation and global climate equilibrium.',
        'hero_image': 'images/topic-polar-oceans.jpg',
        'about_heading': 'About Polar Oceans',
        'about_text': 'Polar Oceans are the primary engines of the global thermohaline conveyor belt. In these freezing, turbulent waters, dense cold and saline water forms beneath sea ice, descending into the deep ocean abyss to drive circulation worldwide. These nutrient-dense waters also absorb immense quantities of atmospheric carbon dioxide and heat.',
        'glance_metrics': [
            {'icon': 'temp', 'val': '–1.9°C Freezing', 'lbl': 'Saline seawater freezing point'},
            {'icon': 'waves', 'val': '4,000+ m Depth', 'lbl': 'Polar ocean abyssal trenches'},
            {'icon': 'trend', 'val': '~150 Sverdrups', 'lbl': 'Circumpolar current volume'},
            {'icon': 'cloud', 'val': '~30% Carbon Sink', 'lbl': 'Oceanic CO₂ sink absorption'},
        ],
        'major_areas': [
            {'icon': 'waves', 'badge': 'blue', 'title': 'Deep Water Formation', 'desc': 'Antarctic Bottom Water generation, brine rejection, and overturning.'},
            {'icon': 'snowflake', 'badge': 'blue', 'title': 'Sea Ice Interplay', 'desc': 'Polynya open-water dynamics, frazil ice growth, and freshwater lenses.'},
            {'icon': 'leaf', 'badge': 'green', 'title': 'Marine Biogeochemistry', 'desc': 'High-nutrient low-chlorophyll zones, iron limitation, and algal blooms.'},
            {'icon': 'layers', 'badge': 'purple', 'title': 'Polar Acidification', 'desc': 'Low-temperature carbonate under-saturation impacting pteropods and shellbuilders.'},
        ],
        'matters_title_prefix': 'Why Polar',
        'matters_title_highlight': 'Oceanography Matters?',
        'matters_desc': 'Polar oceans absorb more than 90% of excess planetary heat and over a quarter of anthropogenic carbon emissions. Alterations to their density gradients or currents directly ripple across marine ecosystems and weather patterns worldwide.',
        'matters_pillars': [
            {'icon': 'waves', 'line1': 'Heat', 'line2': 'Redistribution'},
            {'icon': 'cloud', 'line1': 'Carbon', 'line2': 'Storage'},
            {'icon': 'leaf', 'line1': 'Marine', 'line2': 'Ecosystems'},
        ],
        'cta_title': 'Explore Polar Ocean Resources',
        'cta_desc': 'Access Argo float profiles, oceanographic CTD transects, salinity measurements, and marine science papers.',
        'cta_query': 'ocean',
    },
    'polar-wildlife': {
        'slug': 'polar-wildlife',
        'name': 'Polar Wildlife',
        'title_prefix': 'Polar',
        'title_highlight': 'Wildlife',
        'hero_desc': 'The behavioral ecology, genetic adaptations, and trophic interactions of flora and fauna thriving across extreme high-latitude biomes.',
        'hero_image': 'images/topic-polar-wildlife.jpg',
        'about_heading': 'About Polar Wildlife',
        'about_text': 'Polar Wildlife research explores the marvel of biological survival in sub-zero environments. From marine megafauna such as polar bears, belugas, and leopard seals to microscopic tardigrades and krill swarms, polar biologists study antifreeze glycoproteins, physiological insulation, and the cascading impacts of disappearing sea-ice habitat on species survival.',
        'glance_metrics': [
            {'icon': 'leaf', 'val': '18 Penguin Species', 'lbl': 'Circumpolar marine avifauna'},
            {'icon': 'shield', 'val': '~26,000 Bears', 'lbl': 'Wild Arctic polar bear census'},
            {'icon': 'layers', 'val': '~500 Million Tons', 'lbl': 'Antarctic krill biomass total'},
            {'icon': 'temp', 'val': '–60°C Resistance', 'lbl': 'Extreme physiological tolerance'},
        ],
        'major_areas': [
            {'icon': 'shield', 'badge': 'blue', 'title': 'Apex Predator Tracking', 'desc': 'GPS telemetry on polar bears, orcas, and seals across shifting pack ice.'},
            {'icon': 'waves', 'badge': 'blue', 'title': 'Krill Swarm Dynamics', 'desc': 'Euphausiid reproductive cycles, acoustic biomass surveys, and trophic support.'},
            {'icon': 'leaf', 'badge': 'green', 'title': 'Circumpolar Migration', 'desc': 'Arctic tern 70,000 km annual migration routes and nesting colonies.'},
            {'icon': 'snowflake', 'badge': 'purple', 'title': 'Cryo-Physiology', 'desc': 'Metabolic reduction, brown adipose tissue, and counter-current heat exchange.'},
        ],
        'matters_title_prefix': 'Why Polar',
        'matters_title_highlight': 'Ecology Matters?',
        'matters_desc': 'Polar wildlife species are the living barometers of planetary health. As rapid environmental shifts erode their habitats, understanding their genomic resilience and ecological limits informs global conservation frameworks and biological science.',
        'matters_pillars': [
            {'icon': 'leaf', 'line1': 'Species', 'line2': 'Conservation'},
            {'icon': 'shield', 'line1': 'Biodiversity', 'line2': 'Resilience'},
            {'icon': 'layers', 'line1': 'Genetic', 'line2': 'Adaptation'},
        ],
        'cta_title': 'Explore Polar Wildlife Resources',
        'cta_desc': 'Access wildlife tracking surveys, population census datasets, ecological reports, and biodiversity research papers.',
        'cta_query': 'wildlife',
    },
    'atmospheric-science': {
        'slug': 'atmospheric-science',
        'name': 'Atmospheric Science',
        'title_prefix': 'Atmospheric',
        'title_highlight': 'Science',
        'hero_desc': 'Probing the chemistry, dynamics, and space weather interactions within polar tropospheric, stratospheric, and ionospheric boundaries.',
        'hero_image': 'images/topic-atmospheric-science.jpg',
        'about_heading': 'About Atmospheric Science',
        'about_text': 'Polar Atmospheric Science examines the unique interactions occurring at Earth\'s magnetic and geographic poles. Researchers monitor the stratospheric ozone layer, observe polar mesospheric clouds at the edge of space, study polar vortex oscillations driving mid-latitude cold snaps, and track solar wind particles generating auroral displays.',
        'glance_metrics': [
            {'icon': 'shield', 'val': '24 Million km²', 'lbl': 'Ozone hole seasonal extent'},
            {'icon': 'sun', 'val': '99.9% Shielding', 'lbl': 'UV radiation absorption level'},
            {'icon': 'trend', 'val': '100+ km Altitude', 'lbl': 'Auroral ionospheric height'},
            {'icon': 'temp', 'val': '–80°C Vortex Core', 'lbl': 'Stratospheric jet stream boundary'},
        ],
        'major_areas': [
            {'icon': 'shield', 'badge': 'green', 'title': 'Ozone Layer Chemistry', 'desc': 'Dobson spectrophotometer tracking, halogen chemistry, and recovery timelines.'},
            {'icon': 'cloud', 'badge': 'blue', 'title': 'Polar Vortex Dynamics', 'desc': 'Stratospheric sudden warmings, planetary wave propagation, and Arctic blasts.'},
            {'icon': 'snowflake', 'badge': 'purple', 'title': 'Aerosol & Cloud Physics', 'desc': 'Diamond dust, polar stratospheric clouds, and Arctic haze particle chemistry.'},
            {'icon': 'telescope', 'badge': 'blue', 'title': 'Magnetospheric Geophysics', 'desc': 'Solar flare radiation, geomagnetic storms, and ionospheric radio disturbance.'},
        ],
        'matters_title_prefix': 'Why Atmospheric',
        'matters_title_highlight': 'Science Matters?',
        'matters_desc': 'The polar atmosphere is our planet\'s shield and early-warning radar for atmospheric change. Tracking ozone layer recovery and polar vortex stability protects human health, satellite networks, and global agricultural weather forecasting.',
        'matters_pillars': [
            {'icon': 'shield', 'line1': 'Radiation', 'line2': 'Shielding'},
            {'icon': 'cloud', 'line1': 'Extreme', 'line2': 'Weather'},
            {'icon': 'compass', 'line1': 'Space', 'line2': 'Defense'},
        ],
        'cta_title': 'Explore Atmospheric Science Resources',
        'cta_desc': 'Access ozone sounding profiles, LiDAR atmospheric scans, solar telemetry, and meteorological research publications.',
        'cta_query': 'atmosphere',
    },
    'scientific-expeditions': {
        'slug': 'scientific-expeditions',
        'name': 'Scientific Expeditions',
        'title_prefix': 'Scientific',
        'title_highlight': 'Expeditions',
        'hero_desc': 'The operational logistics, engineering innovation, and field methodologies powering remote exploration across Earth\'s harshest frontiers.',
        'hero_image': 'images/topic-expeditions.jpg',
        'about_heading': 'About Scientific Expeditions',
        'about_text': 'Scientific Expeditions bring scientists and specialized instruments directly into extreme polar environments. Using nuclear and diesel icebreakers, ski-equipped aircraft, automated underwater submersibles, and year-round research stations, modern expeditions combine the legacy of polar pioneers with cutting-edge robotic instrumentation.',
        'glance_metrics': [
            {'icon': 'compass', 'val': '70+ Years Legacy', 'lbl': 'Post-IGY 1957 expedition data'},
            {'icon': 'mountain', 'val': '80+ Outposts', 'lbl': 'Permanent research stations'},
            {'icon': 'compass', 'val': 'Polar Class 1–7', 'lbl': 'Icebreaker hull standards'},
            {'icon': 'sun', 'val': 'Zero-Emission Goal', 'lbl': 'Clean polar station energy'},
        ],
        'major_areas': [
            {'icon': 'compass', 'badge': 'blue', 'title': 'Icebreaker Navigation', 'desc': 'Ice route navigation, automated acoustic mooring, and multi-year drift campaigns.'},
            {'icon': 'mountain', 'badge': 'purple', 'title': 'Deep Field Traverses', 'desc': 'Heavy tracked convoy logistics, subglacial drilling setups, and survival architecture.'},
            {'icon': 'compass', 'badge': 'green', 'title': 'Autonomous Robotics', 'desc': 'Autonomous underwater vehicles, gliders, drone mapping, and sea-ice rovers.'},
            {'icon': 'shield', 'badge': 'blue', 'title': 'Polar Heritage & Safety', 'desc': 'Preserving historic huts, archival navigation records, and field safety telemetry.'},
        ],
        'matters_title_prefix': 'Why Scientific',
        'matters_title_highlight': 'Expeditions Matter?',
        'matters_desc': 'Remote polar field science provides ground-truth validation that no satellite alone can gather. Through brave on-site measurement, international expedition crews ensure our models of Earth\'s climate and geology are verified with real observational facts.',
        'matters_pillars': [
            {'icon': 'compass', 'line1': 'Ground Truth', 'line2': 'Data'},
            {'icon': 'shield', 'line1': 'Engineering', 'line2': 'Innovation'},
            {'icon': 'globe', 'line1': 'Global', 'line2': 'Collaboration'},
        ],
        'cta_title': 'Explore Scientific Expedition Resources',
        'cta_desc': 'Access expedition field reports, vessel tracklogs, station sensor readings, and expedition methodology papers.',
        'cta_query': 'expedition',
    },
}


@login_required
def explore_index(request):
    """Explore polar science — topic overview."""
    context = {
        'active_nav': 'explore',
        'topics': TOPICS,
    }
    return render(request, 'outreach/explore_index.html', context)


def _format_resources(resources):
    """Format resources with display badges, dates, file sizes, and images."""
    default_images = [
        'images/news-iceberg.jpg',
        'images/station-rothera.jpg',
        'images/pub-polar-bears.jpg',
        'images/station-ny-alesund.jpg',
        'images/news-glacier.jpg',
        'images/pub-weddell-sea.jpg',
        'images/topic-arctic-research.jpg',
    ]
    formatted = []
    for idx, r in enumerate(resources):
        item = dict(r)
        rtype = (item.get('resource_type') or 'dataset').lower()
        if rtype == 'dataset':
            item['display_type'] = 'DATASET'
            item['tag_class'] = 'arctic-res-badge-dataset'
            item['filter_type'] = 'dataset'
        elif rtype in ('paper', 'research_paper', 'publication'):
            item['display_type'] = 'PAPER'
            item['tag_class'] = 'arctic-res-badge-paper'
            item['filter_type'] = 'paper'
        elif rtype == 'report':
            item['display_type'] = 'REPORT'
            item['tag_class'] = 'arctic-res-badge-report'
            item['filter_type'] = 'report'
        elif rtype in ('field_guide', 'protocol', 'educational'):
            item['display_type'] = 'FIELD GUIDE'
            item['tag_class'] = 'arctic-res-badge-guide'
            item['filter_type'] = 'field_guide'
        else:
            item['display_type'] = rtype.upper()
            item['tag_class'] = 'arctic-res-badge-dataset'
            item['filter_type'] = 'dataset'
        item['type'] = item['display_type']

        pub_at = str(item.get('published_at') or item.get('created_at') or '')
        item['display_date'] = pub_at[:10] if len(pub_at) >= 10 else '2026-03-28'

        raw_size = item.get('file_size') or '5.0 MB (PDF)'
        if '(' in raw_size and ')' in raw_size:
            item['file_size_display'] = raw_size.split('(')[0].strip()
            item['file_format_display'] = raw_size.split('(')[1].split(')')[0].strip()
        else:
            item['file_size_display'] = raw_size
            item['file_format_display'] = item.get('file_format') or 'PDF'

        item['summary'] = item.get('abstract') or item.get('description') or ''
        img = item.get('image') or default_images[idx % len(default_images)]
        if img.startswith('/static/'):
            img = img[len('/static/'):]
        if img.startswith('img/'):
            img = 'images/' + img[len('img/'):]
        item['image'] = img

        formatted.append(item)
    return formatted


# Real Arctic Resources Fallback (28 Resources with Unique Images)
REAL_ARCTIC_RESOURCES = [
    # 1. DATASETS
    {
        'id': 'arctic_ds_01',
        'title': 'Pan-Arctic Sea Ice Thickness and Volume Records (CryoSat-2 / ICESat-2, 2010–2026)',
        'abstract': 'Monthly gridded polar sea ice thickness and freeboard anomalies across the Arctic Ocean Basin derived from synchronized radar (SIRAL) and spaceborne laser altimetry (ATLAS), tracking multi-year ice volume decline and seasonal thinning rates.',
        'authors': 'Dr. R. Tilling, Dr. A. Petty, NASA / ESA CryoSat Science Team',
        'resource_type': 'dataset',
        'status': 'published',
        'doi': '10.5067/8S23J02967',
        'file_size': '184.2 MB (NetCDF4 / GeoTIFF)',
        'image': 'images/resources/ds-01-cryosat-ice.jpg',
        'published_at': '2026-03-28T14:00:00Z',
    },
    {
        'id': 'arctic_ds_02',
        'title': 'Greenland Ice Sheet Velocity and Terminus Retreat (Sentinel-1 / Landsat-8)',
        'abstract': 'Comprehensive annual ice velocity mosaics for all fast-flowing Greenland outlet glaciers (Jakobshavn, Helheim, Petermann) measured with radar speckle tracking and offset feature tracking.',
        'authors': 'Dr. I. Joughin, Polar Ice Velocity Mapping Working Group',
        'resource_type': 'dataset',
        'status': 'published',
        'doi': '10.5067/146059G8H847',
        'file_size': '92.4 MB (HDF5 / NetCDF)',
        'image': 'images/resources/ds-02-greenland-glacier.jpg',
        'published_at': '2026-02-20T10:00:00Z',
    },
    {
        'id': 'arctic_ds_03',
        'title': 'Arctic Ocean Basin Hydrographic CTD and Geochemical Profiles (MOSAiC Expedition 2019–2021)',
        'abstract': 'Full-depth ocean salinity, temperature, oxygen isotopes, and nutrient profiles acquired along the transpolar drift of the RV Polarstern across the central Arctic Basin.',
        'authors': 'MOSAiC Oceanography Team, Alfred Wegener Institute (AWI) & PANGAEA',
        'resource_type': 'dataset',
        'status': 'published',
        'doi': '10.1594/PANGAEA.931215',
        'file_size': '148.6 MB (ASCII / NetCDF)',
        'image': 'images/resources/ds-03-mosaic-ctd.jpg',
        'published_at': '2025-11-14T08:30:00Z',
    },
    {
        'id': 'arctic_ds_04',
        'title': 'Circumpolar Active Layer and Ground Thermal Monitoring Network (CALM / GTN-P 1990–2025)',
        'abstract': 'Standardized active layer thaw depth measurements and borehole temperature time series recorded at over 260 monitoring stations across northern Canada, Alaska, Siberia, and Svalbard.',
        'authors': 'Global Terrestrial Network for Permafrost (GTN-P) & NSIDC',
        'resource_type': 'dataset',
        'status': 'published',
        'doi': '10.5067/CALM-GTNP-2025',
        'file_size': '68.3 MB (CSV / GeoPackage)',
        'image': 'images/resources/ds-04-permafrost-borehole.jpg',
        'published_at': '2025-08-19T12:00:00Z',
    },
    {
        'id': 'arctic_ds_05',
        'title': 'Circumpolar Arctic Vegetation Phenology and NDVI Trends (MODIS / Sentinel-2, 2000–2025)',
        'abstract': '25-year time-series of Normalized Difference Vegetation Index (NDVI) anomalies documenting the greening and browning transitions of the circumpolar Arctic tundra biome.',
        'authors': 'Dr. H. Epstein, Arctic Tundra Greenness Consortium & NASA ABoVE',
        'resource_type': 'dataset',
        'status': 'published',
        'doi': '10.3334/ORNLDAAC/1842',
        'file_size': '312.0 MB (GeoTIFF / Cloud-Optimized)',
        'image': 'images/resources/ds-05-arctic-vegetation.jpg',
        'published_at': '2025-05-10T15:45:00Z',
    },
    {
        'id': 'arctic_ds_06',
        'title': 'Beaufort Gyre Freshwater Content and Sea Surface Dynamic Topography (1995–2025)',
        'abstract': 'Moored hydrographic telemetry, bottom pressure sensors, and satellite altimetry documenting the decadal accumulation and halocline stabilization of liquid freshwater in the Canada Basin.',
        'authors': 'Dr. A. Proshutinsky, Woods Hole Oceanographic Institution (WHOI)',
        'resource_type': 'dataset',
        'status': 'published',
        'doi': '10.5067/BG-FWC-2025',
        'file_size': '115.4 MB (NetCDF4 / CSV)',
        'image': 'images/resources/ds-06-beaufort-gyre.jpg',
        'published_at': '2025-03-05T09:15:00Z',
    },
    {
        'id': 'arctic_ds_07',
        'title': 'Arctic Atmospheric Sounding and Radiosonde Profiling Archive (Ny-Ålesund / Alert / Summit, 2015–2026)',
        'abstract': 'High-resolution daily thermodynamic soundings capturing tropospheric inversion layers, Arctic haze layers, and stratospheric polar vortex boundary temperatures across 3 high-latitude observatories.',
        'authors': 'International Arctic Atmospheric Observatory Network (IAAON)',
        'resource_type': 'dataset',
        'status': 'published',
        'doi': '10.1594/PANGAEA.942110',
        'file_size': '74.8 MB (NetCDF / ASCII)',
        'image': 'images/resources/ds-07-radiosonde-sounding.jpg',
        'published_at': '2025-01-18T14:00:00Z',
    },

    # 2. PAPERS
    {
        'id': 'arctic_pr_01',
        'title': 'Permafrost Carbon Feedback: Airborne Infrared and Flux Chamber Transects in Eastern Siberia',
        'abstract': 'Synthesis of three summer seasons measuring methane ebullition and thermokarst subsidence across the Lena River delta. Estimates annual isotopic ratios indicating thermogenic vs biogenic methane outgassing under accelerated permafrost degradation.',
        'authors': 'Dr. M. Sverdrup, Dr. O. Chernova, Circumpolar Flux Network',
        'resource_type': 'paper',
        'status': 'published',
        'doi': '10.1088/1748-9326/ad2891',
        'file_size': '12.6 MB (PDF + GIS Layers)',
        'image': 'images/resources/pr-01-methane-flux.jpg',
        'published_at': '2026-03-11T09:00:00Z',
    },
    {
        'id': 'arctic_pr_02',
        'title': 'Arctic Amplification Mechanisms and Mid-Latitude Atmospheric Blocking Patterns',
        'abstract': 'Empirical and numerical investigation into how enhanced Arctic boundary layer heating weakens the polar jet stream, inducing persistent Rossby wave meanders and extreme winter weather events across Eurasia and North America.',
        'authors': 'Dr. K. Overland, Dr. J. Francis, Polar Meteorology Collaborative',
        'resource_type': 'paper',
        'status': 'published',
        'doi': '10.1038/s41558-022-01539-7',
        'file_size': '4.8 MB (PDF)',
        'image': 'images/resources/pr-02-polar-vortex.jpg',
        'published_at': '2026-01-18T10:00:00Z',
    },
    {
        'id': 'arctic_pr_03',
        'title': 'Accelerated Inflow of Atlantic Water Drives Basal Melting of Svalbard Tidewater Glaciers',
        'abstract': 'Moored acoustic Doppler current profilers in Kongsfjorden reveal pulsed intrusions of transformed Atlantic Water accelerating ice calving and terminus submarine melt rates by 35% over the past decade.',
        'authors': 'Dr. S. Falk-Petersen, Dr. C. Lydersen, Norwegian Polar Institute',
        'resource_type': 'paper',
        'status': 'published',
        'doi': '10.1029/2023JC020412',
        'file_size': '6.4 MB (PDF)',
        'image': 'images/resources/pr-03-atlantic-water.jpg',
        'published_at': '2025-10-04T11:15:00Z',
    },
    {
        'id': 'arctic_pr_04',
        'title': 'Trophic Mismatches and Shifting Caloric Budgets in Arctic Marine Apex Predators',
        'abstract': 'Long-term GPS tracking and bioenergetic modeling of Beaufort Sea polar bears demonstrating increased foraging energetics and dietary shifts towards open-water seal species as pack ice retreat accelerates.',
        'authors': 'Dr. A. Derocher, Dr. I. Stirling, Polar Ecology Working Group',
        'resource_type': 'paper',
        'status': 'published',
        'doi': '10.1111/gcb.16854',
        'file_size': '8.2 MB (PDF)',
        'image': 'images/resources/pr-04-polar-bear-seaice.jpg',
        'published_at': '2025-07-22T14:20:00Z',
    },
    {
        'id': 'arctic_pr_05',
        'title': 'Atmospheric River Intrusions Trigger Rapid Winter Sea Ice Loss Events in the Barents Sea',
        'abstract': 'Satellite radiometer and dropsonde analysis showing intense episodic moisture plumes causing surface thermal radiation spikes, preventing winter refreezing across the high-latitude marginal ice zone.',
        'authors': 'Dr. L. Koenig, Dr. P. Taylor, Arctic Atmospheric Research Consortium',
        'resource_type': 'paper',
        'status': 'published',
        'doi': '10.1038/s41467-023-41289-w',
        'file_size': '5.1 MB (PDF)',
        'image': 'images/resources/pr-05-atmospheric-river.jpg',
        'published_at': '2025-04-02T09:40:00Z',
    },
    {
        'id': 'arctic_pr_06',
        'title': 'Methane Ebullition Dynamics from Thawing Subsea Permafrost on the Laptev Sea Shelf',
        'abstract': 'Sonar imagery, water column acoustic backscatter, and isotopic sampling indicating sustained bubbling of subsea permafrost gas hydrates into shallow Arctic shelf waters.',
        'authors': 'Dr. N. Shakhova, Dr. I. Semiletov, International Siberian Shelf Study',
        'resource_type': 'paper',
        'status': 'published',
        'doi': '10.1038/s41561-024-01388-z',
        'file_size': '9.7 MB (PDF)',
        'image': 'images/resources/pr-06-subsea-methane.jpg',
        'published_at': '2024-12-14T11:00:00Z',
    },
    {
        'id': 'arctic_pr_07',
        'title': 'Snowpack Metamorphism and Microwave Emission Modeling Across Greenland Percolation Facies',
        'abstract': 'Field snow pit micro-tomography and satellite passive microwave radiometry constraining refreezing ice lenses and meltwater retention within the firn aquifer matrix.',
        'authors': 'Dr. M. Tedesco, Dr. L. Fettweis, Greenland Surface Mass Balance Group',
        'resource_type': 'paper',
        'status': 'published',
        'doi': '10.5194/tc-18-2195-2024',
        'file_size': '7.3 MB (PDF)',
        'image': 'images/resources/pr-07-snow-stratigraphy.jpg',
        'published_at': '2024-09-08T15:30:00Z',
    },

    # 3. REPORTS
    {
        'id': 'arctic_rp_01',
        'title': 'State of the Arctic Climate 2024: Synthesis of Circumpolar Indicators',
        'abstract': 'An annual consensus assessment of key climate indicators in the Arctic region, documenting continuous surface air warming, shrinking summer sea ice extent, rapid coastal erosion, and expanding tundra shrubification.',
        'authors': 'NOAA Arctic Research Program & Circumpolar Arctic Council Working Group',
        'resource_type': 'report',
        'status': 'published',
        'doi': '10.25923/7949-a035',
        'file_size': '8.4 MB (PDF)',
        'image': 'images/resources/rp-01-arctic-climate.jpg',
        'published_at': '2025-02-14T11:00:00Z',
    },
    {
        'id': 'arctic_rp_02',
        'title': 'AMAP Arctic Ocean Acidification and Marine Ecosystem Vulnerability Assessment',
        'abstract': 'Comprehensive ministerial report documenting aragonite under-saturation across the Beaufort, Chukchi, and Barents Seas driven by low-temperature cold water CO2 absorption and sea ice melt freshwater pulses.',
        'authors': 'Arctic Monitoring and Assessment Programme (AMAP) Marine Expert Group',
        'resource_type': 'report',
        'status': 'published',
        'doi': '10.5281/zenodo.7821940',
        'file_size': '16.5 MB (PDF)',
        'image': 'images/resources/rp-02-ocean-acidification.jpg',
        'published_at': '2025-09-30T13:30:00Z',
    },
    {
        'id': 'arctic_rp_03',
        'title': 'Arctic Human Development Report III: Regional Transitions, Demographics and Infrastructure',
        'abstract': 'Multi-disciplinary evaluation of socioeconomic resilience, permafrost thaw impacts on northern civic infrastructure, clean energy transitions, and healthcare delivery in isolated Arctic communities.',
        'authors': 'Stefansson Arctic Institute & Sustainable Development Working Group (SDWG)',
        'resource_type': 'report',
        'status': 'published',
        'doi': '10.6027/Nord2024-001',
        'file_size': '19.2 MB (PDF)',
        'image': 'images/resources/rp-03-arctic-settlement.jpg',
        'published_at': '2025-06-18T10:15:00Z',
    },
    {
        'id': 'arctic_rp_04',
        'title': 'Circumpolar Biodiversity Monitoring Program: Arctic Terrestrial Assessment',
        'abstract': 'Benchmark census on high-latitude fauna, documenting caribou herd migration disruptions, arthropod assemblage northward shifts, and wetland degradation across the circumpolar north.',
        'authors': 'Conservation of Arctic Flora and Fauna (CAFF) & Arctic Council',
        'resource_type': 'report',
        'status': 'published',
        'doi': '10.25607/OBP-1845',
        'file_size': '22.1 MB (PDF)',
        'image': 'images/resources/rp-04-muskoxen-biodiversity.jpg',
        'published_at': '2025-03-12T16:00:00Z',
    },
    {
        'id': 'arctic_rp_05',
        'title': 'Arctic Shipping Traffic and Environmental Risk Report (PAME 2025)',
        'abstract': 'Comprehensive spatial density analysis of maritime traffic through the Northern Sea Route and Northwest Passage, including black carbon deposition rates and underwater acoustic footprint modeling.',
        'authors': 'Protection of the Arctic Marine Environment (PAME) Working Group',
        'resource_type': 'report',
        'status': 'published',
        'doi': '10.5281/zenodo.10048291',
        'file_size': '11.7 MB (PDF)',
        'image': 'images/resources/rp-05-arctic-shipping.jpg',
        'published_at': '2025-01-29T11:45:00Z',
    },
    {
        'id': 'arctic_rp_06',
        'title': 'Arctic Wildfire Regimes and Black Carbon Deposition on Glacial Surfaces',
        'abstract': 'Evaluation of intensifying high-latitude boreal wildfire seasons, quantifying aerosol transport and albedo reduction over the Greenland ice sheet and Arctic sea ice floes.',
        'authors': 'AMAP Climate Expert Group & European Environment Agency',
        'resource_type': 'report',
        'status': 'published',
        'doi': '10.5281/zenodo.8923410',
        'file_size': '14.3 MB (PDF)',
        'image': 'images/resources/rp-06-wildfire-black-carbon.jpg',
        'published_at': '2024-11-05T08:30:00Z',
    },
    {
        'id': 'arctic_rp_07',
        'title': 'Emergency Preparedness and Maritime Environmental Response in Polar Waters (EPPR 2025)',
        'abstract': 'Comprehensive circumpolar operational assessment of oil spill containment capabilities in ice-infested waters, heavy fuel oil ban implementations, and remote community rescue logistics.',
        'authors': 'Emergency Prevention, Preparedness and Response (EPPR) Working Group',
        'resource_type': 'report',
        'status': 'published',
        'doi': '10.5281/zenodo.10428711',
        'file_size': '13.8 MB (PDF)',
        'image': 'images/resources/rp-07-polar-emergency.jpg',
        'published_at': '2024-08-22T14:10:00Z',
    },

    # 4. FIELD GUIDES
    {
        'id': 'arctic_fg_01',
        'title': 'Polar Observation Field Guide v2.0: Practical Handbook for Arctic Field Scientists',
        'abstract': 'Practical guide for conducting fieldwork in Arctic and sub-Arctic research stations: cryogenic equipment handling, polar bear deterrence safety protocols, sea-ice traverse assessments, and community engagement protocols.',
        'authors': 'INTERACT Station Managers Forum & International Arctic Science Committee (IASC)',
        'resource_type': 'field_guide',
        'status': 'published',
        'doi': '10.2312/interact.2024.002',
        'file_size': '5.2 MB (PDF)',
        'image': 'images/resources/fg-01-polar-fieldwork.jpg',
        'published_at': '2024-11-20T10:00:00Z',
    },
    {
        'id': 'arctic_fg_02',
        'title': 'Borehole Permafrost Thermal Monitoring Protocol and Soil Core Preservation Manual',
        'abstract': 'Standardized operational procedures for deep permafrost thermistor cable installations, zero-curtain duration calculations, and cryostratigraphic sample preservation under sub-zero field logistics.',
        'authors': 'Global Terrestrial Network for Permafrost (GTN-P) & Circumpolar Active Layer Network',
        'resource_type': 'field_guide',
        'status': 'published',
        'doi': '10.5194/tc-16-3245-2022',
        'file_size': '7.9 MB (PDF Guide)',
        'image': 'images/resources/fg-02-permafrost-soil-core.jpg',
        'published_at': '2024-10-15T09:00:00Z',
    },
    {
        'id': 'arctic_fg_03',
        'title': 'Arctic Sea Ice Surface Radiation & Albedo Field Measurement Protocols',
        'abstract': 'Operational calibration and deployment handbook for spectral radiometers, pyranometers, and drone-mounted surface reflectance mapping over snow, bare ice, and melt ponds.',
        'authors': 'Dr. D. Perovich, MOSAiC Ice Physics Team & CRREL',
        'resource_type': 'field_guide',
        'status': 'published',
        'doi': '10.21236/ADA628104',
        'file_size': '6.3 MB (PDF)',
        'image': 'images/resources/fg-03-albedo-radiation.jpg',
        'published_at': '2024-06-25T13:20:00Z',
    },
    {
        'id': 'arctic_fg_04',
        'title': 'Safety & Survival Guidelines for High-Latitude Glaciological Expeditions',
        'abstract': 'Essential field handbook covering crevasse rescue techniques, emergency cold-weather sheltering, satellite telemetry distress communication, and extreme wind survival protocols on ice caps.',
        'authors': 'Arctic Logistics & Expedition Safety Commission (ALESC)',
        'resource_type': 'field_guide',
        'status': 'published',
        'doi': '10.5281/zenodo.6948201',
        'file_size': '4.5 MB (Field Pocket Guide)',
        'image': 'images/resources/fg-04-glacier-safety.jpg',
        'published_at': '2024-04-10T08:00:00Z',
    },
    {
        'id': 'arctic_fg_05',
        'title': 'Circumpolar Arctic Plant Specimen Collection & Herbarium Sampling Protocol',
        'abstract': 'Step-by-step botanical voucher collection, silica gel tissue desiccation for genomic sequencing, GPS georeferencing, and indigenous land consent protocols across Arctic tundra habitats.',
        'authors': 'Arctic Flora Network & International Association for Plant Taxonomy',
        'resource_type': 'field_guide',
        'status': 'published',
        'doi': '10.12705/afn.2023.01',
        'file_size': '5.8 MB (PDF + Checklist)',
        'image': 'images/resources/fg-05-botanical-herbarium.jpg',
        'published_at': '2024-02-17T11:30:00Z',
    },
    {
        'id': 'arctic_fg_06',
        'title': 'Winter Snow Water Equivalent (SWE) Core Profiling and Pit Chemistry Manual',
        'abstract': 'Standard operational field methodology for snow cutter calibration, stratigraphy grain classification, micro-penetrometer measurements, and non-destructive SWE density profiling.',
        'authors': 'Dr. M. Sturm, Cold Regions Research and Engineering Laboratory (CRREL)',
        'resource_type': 'field_guide',
        'status': 'published',
        'doi': '10.21236/ADA591204',
        'file_size': '6.1 MB (PDF Manual)',
        'image': 'images/resources/fg-06-snow-swe-coring.jpg',
        'published_at': '2023-11-19T09:00:00Z',
    },
    {
        'id': 'arctic_fg_07',
        'title': 'Small Boat Operations and Oceanographic Mooring Rigging in Ice-Strewn Waters',
        'abstract': 'Practical rigging instructions for acoustic releases, sub-surface syntactic foam buoyancy packages, tether tension monitors, and Zodiac maneuvering in marginal ice drift.',
        'authors': 'Arctic Marine Operations Steering Committee & University of Alaska Fairbanks',
        'resource_type': 'field_guide',
        'status': 'published',
        'doi': '10.25607/OBP-1922',
        'file_size': '8.5 MB (Illustrated Field Manual)',
        'image': 'images/resources/fg-07-zodiac-ice-boat.jpg',
        'published_at': '2023-08-14T13:45:00Z',
    },
]

REAL_ARCTIC_ARTICLES = [
    {
        'id': 'arctic_art_01',
        'title': 'The Vanishing Ice Margin: Tracking Multi-Year Sea Ice Loss in Fram Strait',
        'summary': 'Transpolar drift dynamics and export monitoring through Fram Strait reveal accelerating loss of multi-year ice floes exceeding 4 meters in core thickness.',
        'author': 'Dr. Henrik Lindemann',
        'published_at': '2026-03-24',
    },
    {
        'id': 'arctic_art_02',
        'title': 'Permafrost Thaw Lakes: How Thermokarst Subsidence Reshapes the Siberian Tundra',
        'summary': 'Airborne LiDAR and radar interferometry document thousands of expanding thermokarst water bodies releasing ancient Pleistocene methane into the Arctic troposphere.',
        'author': 'Dr. Elena Rostova',
        'published_at': '2026-03-08',
    },
    {
        'id': 'arctic_art_03',
        'title': 'Ny-Ålesund High-Arctic Atmospheric Observatory: 40 Years of Baseline Aerosol Chemistry',
        'summary': 'Located at 78°55\'N in Svalbard, continuous aerosol spectrometry documents the seasonal evolution of Arctic haze, sulfate transport from mid-latitudes, and spring ozone depletion.',
        'author': 'Dr. Thorsten Brandt',
        'published_at': '2026-02-15',
    },
]


@login_required
def topic_detail(request, slug):
    """Individual topic landing page with related articles and resources."""
    topic = TOPIC_MAP.get(slug)
    if not topic:
        raise Http404("Topic not found")

    # Find category matching this topic (gracefully degraded if DB is unavailable)
    category = None
    articles = []
    resources = []
    try:
        category = CategoryRepository.find_by_slug(slug)
        cat_id = category['_id'] if category else None
        if cat_id:
            articles = ArticleRepository.published(limit=10, category_id=cat_id)
            resources = ResourceRepository.published(limit=40, category_id=cat_id)
    except Exception as e:
        logger.warning("Database unavailable loading content for topic %s: %s", slug, e)

    # Use rich fallback data if DB returned empty
    if slug == 'arctic-research':
        if not resources:
            resources = REAL_ARCTIC_RESOURCES
        if not articles:
            articles = REAL_ARCTIC_ARTICLES

    # Format resources for rich card display
    formatted_resources = _format_resources(resources)

    # Featured resources: all formatted resources for interactive filtering
    featured_resources = formatted_resources

    # Rich domain configuration
    topic_config = TOPIC_CONFIGS.get(slug)
    if not topic_config:
        topic_config = {
            'slug': slug,
            'name': topic['name'],
            'title_prefix': topic['name'].split(' ')[0] if ' ' in topic['name'] else topic['name'],
            'title_highlight': topic['name'].split(' ')[1] if ' ' in topic['name'] else 'Science',
            'hero_desc': topic.get('description', ''),
            'hero_image': ('images/' + topic['image'][4:] if topic.get('image', '').startswith('img/') else topic.get('image', 'images/hero-panorama.png')),
            'about_heading': f"About {topic['name']}",
            'about_text': topic.get('description', ''),
            'glance_metrics': [
                {'icon': 'temp', 'val': '–40°C to 10°C', 'lbl': 'Typical temperature'},
                {'icon': 'layers', 'val': topic.get('resources_count', '300+'), 'lbl': 'Indexed resources'},
                {'icon': 'sun', 'val': '24 Hours', 'lbl': 'Daylight in summer'},
                {'icon': 'trend', 'val': 'High Priority', 'lbl': 'Research monitoring'},
            ],
            'major_areas': [
                {'icon': 'snowflake', 'badge': 'blue', 'title': 'Cryosphere Research', 'desc': 'Observational analysis of high-latitude ice systems.'},
                {'icon': 'layers', 'badge': 'purple', 'title': 'Stratigraphic Modeling', 'desc': 'Historical data layers and physical core profiling.'},
                {'icon': 'leaf', 'badge': 'green', 'title': 'Biosphere Protection', 'desc': 'Ecological sustainability and species tracking.'},
                {'icon': 'mountain', 'badge': 'blue', 'title': 'Field Campaigns', 'desc': 'Active fieldwork and station telemetry outposts.'},
            ],
            'matters_title_prefix': f"Why {topic['name']}",
            'matters_title_highlight': 'Matters?',
            'matters_desc': f"{topic['name']} is pivotal for understanding our planet's interconnected environmental balance.",
            'matters_pillars': [
                {'icon': 'cloud', 'line1': 'Climate', 'line2': 'Stability'},
                {'icon': 'waves', 'line1': 'Sea-Level', 'line2': 'Defense'},
                {'icon': 'leaf', 'line1': 'Biodiversity', 'line2': 'Protection'},
            ],
            'cta_title': f"Explore {topic['name']} Resources",
            'cta_desc': f"Access research papers, datasets, reports, and scientific publications on {topic['name']}.",
            'cta_query': slug,
        }

    context = {
        'active_nav': 'explore',
        'topic': topic,
        'topic_config': topic_config,
        'category': category,
        'articles': articles,
        'resources': formatted_resources,
        'featured_resources': featured_resources,
    }

    if slug == 'arctic-research':
        return render(request, 'outreach/arctic_research.html', context)
    return render(request, 'outreach/topic_detail.html', context)


@login_required
def article_detail(request, article_id):
    """Full article reading page."""
    article = ArticleRepository.find_by_id(article_id)
    if not article or article.get('status') != 'published':
        raise Http404("Article not found")

    category = None
    if article.get('category_id'):
        category = CategoryRepository.find_by_id(article['category_id'])

    # Related articles (same category)
    related = []
    if category:
        related = [a for a in ArticleRepository.published(limit=4, category_id=category['_id']) if a['_id'] != article['_id']][:3]

    context = {
        'active_nav': 'explore',
        'article': article,
        'category': category,
        'related_articles': related,
    }
    return render(request, 'outreach/article_detail.html', context)
