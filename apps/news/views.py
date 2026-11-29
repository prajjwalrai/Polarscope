"""
News views — news listing and detail pages.
"""
import math
import logging
from django.shortcuts import render
from database.repositories.content import NewsRepository
from accounts.decorators import login_required

logger = logging.getLogger('polar')

PER_PAGE = 15

TYPE_LABELS = {
    'research_update': 'Research Update',
    'expedition_dispatch': 'Expedition Dispatch',
    'announcement': 'Announcement',
    'discovery': 'Discovery',
    'event': 'Event',
}

FALLBACK_NEWS = [
    {
        'id': 'news_01',
        '_id': 'news_01',
        'title': 'Deep-Drilling Campaign Reaches 3,000-Meter Target at Little Dome C',
        'summary': 'The Beyond EPICA consortium announces successful retrieval of continuous ice cores dating back to 1.5 million years, uncovering climate dynamics across the Mid-Pleistocene Transition.',
        'body': 'After three seasons of round-the-clock drilling operations, the international field team at Little Dome C reached bedrock at a final depth of 3,115 meters. Preliminary dielectric profiling confirms that the basal ice layers preserve an uninterrupted atmospheric sequence extending back 1.5 million years.',
        'news_type': 'announcement',
        'source': 'Dome C Field Camp',
        'location': 'East Antarctic Plateau',
        'published_at': '2026-03-24'
    },
    {
        'id': 'news_02',
        '_id': 'news_02',
        'title': 'Research Vessel Sir David Attenborough Departs Port Stanley for Bellingshausen Sea',
        'summary': 'The 60-day oceanographic cruise will deploy moored sediment traps and continuous plankton recorders across newly exposed coastal polynyas.',
        'body': 'Equipped with heavy seismic reflection systems and automated biological profilers, the expedition crew has embarked on its winter science leg to investigate rapid changes in benthic habitats following shelf iceberg detachment.',
        'news_type': 'expedition_dispatch',
        'source': 'Falkland Islands Logistics Depot',
        'location': 'Port Stanley / Bellingshausen Sea',
        'published_at': '2026-04-02'
    },
    {
        'id': 'news_03',
        '_id': 'news_03',
        'title': 'Ny-Ålesund Atmospheric Observatory Records Earliest Spring Ozone Recovery',
        'summary': 'Balloon-borne ozonesonde profiles over Svalbard show stratospheric column recovery two weeks ahead of the 20-year climatological baseline.',
        'body': 'Continuous lidar and Dobson spectrophotometer measurements at Zeppelin Station indicate that early polar vortex breakup facilitated rapid mid-latitude air mass mixing across the European Arctic.',
        'news_type': 'research_update',
        'source': 'Zeppelin Atmospheric Observatory',
        'location': 'Ny-Ålesund, Svalbard',
        'published_at': '2026-04-10'
    },
    {
        'id': 'news_04',
        '_id': 'news_04',
        'title': 'Autonomous Submersible Maps Previously Uncharted Sub-Ice Cavities Beneath Thwaites',
        'summary': 'Acoustic multibeam sonar surveys beneath the Eastern Ice Shelf reveal steep basal terrace formations accelerating warm-water intrusion.',
        'body': 'Deployed through a 600-meter hot-water borehole, the AUV completed 14 hours of autonomous navigation, capturing sub-meter bathymetry and high-frequency salinity gradients along the grounding zone.',
        'news_type': 'discovery',
        'source': 'International Thwaites Glacier Collaboration',
        'location': 'Amundsen Sea, West Antarctica',
        'published_at': '2026-04-18'
    },
    {
        'id': 'news_05',
        '_id': 'news_05',
        'title': 'Arctic Science Ministerial Symposium 2026 Opens Call for Data Contributions',
        'summary': 'Polar data centers and early-career researchers are invited to submit interoperable cryosphere datasets and field protocols before June 15.',
        'body': 'This year’s symposium focuses on Pan-Arctic permafrost carbon accounting, community-led coastal observing networks, and open-access satellite altimetry harmonization.',
        'news_type': 'event',
        'source': 'Arctic Council Secretariat',
        'location': 'Tromsø, Norway / Virtual',
        'published_at': '2026-04-25'
    },
    {
        'id': 'news_06',
        '_id': 'news_06',
        'title': 'MOSAiC Buoy Network Reports Thinning Multi-Year Ice Across Central Arctic Basin',
        'summary': 'Autonomous ice mass-balance buoys drifting toward Fram Strait indicate a 14% reduction in winter thermodynamic ice growth compared to 2020.',
        'body': 'Telemetry transmitted via Iridium satellites shows sustained ocean heat flux from the Atlantic water layer delaying basal freezing beneath second-year floes.',
        'news_type': 'research_update',
        'source': 'Central Arctic Buoy Array',
        'location': 'Fram Strait / 84°N',
        'published_at': '2026-05-03'
    },
    {
        'id': 'news_07',
        '_id': 'news_07',
        'title': 'New Subglacial Lake Network Identified Under East Antarctic Dome A',
        'summary': 'Airborne ice-penetrating radar transects uncover 18 interconnected subglacial reservoirs cycling meltwater beneath 3.8 km of ice.',
        'body': 'Phase-sensitive radar interferometry detected seasonal surface elevation shifts of up to 1.2 meters, confirming active basal drainage events along the Gamburtsev Mountain flanks.',
        'news_type': 'discovery',
        'source': 'Polar Airborne Geophysics Consortium',
        'location': 'Dome A, East Antarctica',
        'published_at': '2026-05-12'
    },
    {
        'id': 'news_08',
        '_id': 'news_08',
        'title': 'Summit Station Completes Winterover Resupply and Radiation Array Calibration',
        'summary': 'LC-130 ski-equipped aircraft delivered 12 metric tons of cryogenic instrumentation and solar-powered eddy-covariance towers to central Greenland.',
        'body': 'Technicians completed baseline calibration of the broadband pyrgeometer and snow-albedo sensors ahead of the peak melt-season observation window.',
        'news_type': 'expedition_dispatch',
        'source': 'Summit Camp Operations',
        'location': 'Greenland Ice Sheet (72°N)',
        'published_at': '2026-05-19'
    },
    {
        'id': 'news_09',
        '_id': 'news_09',
        'title': 'CryoSat-2 and ICESat-2 Joint Calibration Workshop Scheduled for September',
        'summary': 'Cryosphere remote-sensing teams will convene in Hobart to align radar and laser freeboard retrievals for the 2026–2027 Austral Summer.',
        'body': 'Sessions will cover snow-depth uncertainty reduction, waveform retracking over rough deformed sea ice, and open-source Python processing pipelines.',
        'news_type': 'event',
        'source': 'Polar Remote Sensing Working Group',
        'location': 'Hobart, Tasmania',
        'published_at': '2026-05-27'
    },
    {
        'id': 'news_10',
        '_id': 'news_10',
        'title': 'Open-Access Polar Telemetry API v2.4 Released for Partner Stations',
        'summary': 'Updated schema supports real-time permafrost borehole thermistors, AWS wind-gust streams, and automated DOI minting for field logs.',
        'body': 'Partner observatories in Svalbard, Toolik Lake, and McMurdo Sound can now stream standardized JSON-LD metadata directly into the PolarScope Knowledge Repository.',
        'news_type': 'announcement',
        'source': 'PolarScope Infrastructure Team',
        'location': 'Global Polar Network',
        'published_at': '2026-06-04'
    },
]


def _format_news_item(item):
    """Normalize display_type and display_date fields for news cards."""
    raw_type = item.get('news_type') or item.get('type') or 'bulletin'
    item['display_type'] = TYPE_LABELS.get(raw_type, raw_type.replace('_', ' ').title())
    pub = str(item.get('published_at') or item.get('created_at') or 'Recent')
    item['display_date'] = pub[:10] if len(pub) >= 10 and pub[:4].isdigit() else pub
    return item


@login_required
def news_list(request):
    """News listing with type filters and pagination."""
    news_type = request.GET.get('type', '')

    try:
        total = NewsRepository.count_published(news_type=news_type or None)

        try:
            page = max(1, int(request.GET.get('page', 1)))
        except (ValueError, TypeError):
            page = 1
        total_pages = max(1, math.ceil(total / PER_PAGE))
        page = min(page, total_pages)
        skip = (page - 1) * PER_PAGE

        page_range = []
        for p in range(1, total_pages + 1):
            if p == 1 or p == total_pages or abs(p - page) <= 2:
                page_range.append(p)
            elif page_range and page_range[-1] != '...':
                page_range.append('...')

        news = NewsRepository.published(skip=skip, limit=PER_PAGE, news_type=news_type or None)
    except Exception as e:
        logger.warning("Database unavailable in news_list: %s", e)
        news = [dict(n) for n in FALLBACK_NEWS]
        if news_type:
            news = [n for n in news if n.get('news_type') == news_type]
        total = len(news)
        total_pages = 1
        page = 1
        page_range = [1]

    news = [_format_news_item(n) for n in news]
    news_type_choices = [{'value': t, 'label': TYPE_LABELS.get(t, t.replace('_', ' ').title())} for t in NewsRepository.TYPES]

    context = {
        'active_nav': 'news',
        'news_items': news,
        'total': total,
        'selected_type': news_type,
        'news_types': NewsRepository.TYPES,
        'news_type_choices': news_type_choices,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'news/list.html', context)


@login_required
def news_detail(request, news_id):
    """Single news item detail page."""
    item = None
    try:
        item = NewsRepository.find_by_id(news_id)
    except Exception as e:
        logger.warning("Database unavailable in news_detail: %s", e)
    if not item:
        item = next((dict(n) for n in FALLBACK_NEWS if n['id'] == news_id), dict(FALLBACK_NEWS[0], id=news_id))

    item = _format_news_item(item)

    context = {
        'active_nav': 'news',
        'item': item,
    }
    return render(request, 'news/detail.html', context)
