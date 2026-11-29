"""
Media gallery views — browse and view media assets.
"""
import math
import logging
from django.shortcuts import render
from django.templatetags.static import static
from database.repositories.content import MediaAssetRepository, CategoryRepository
from database.repositories.base import to_object_id
from accounts.decorators import login_required

logger = logging.getLogger('polar')

PER_PAGE = 18

MEDIA_TYPE_LABELS = {
    'photo': 'Photography',
    'video': 'Expedition Video',
    'audio': 'Hydrophone Audio',
    'document': 'Field Documentation',
}

# 12 distinct media assets with unique subjects, media types, and actual files on disk
FALLBACK_MEDIA = [
    {
        '_id': 'media_01',
        'id': 'media_01',
        'title': 'Glacial Calving Event at Jakobshavn Isbræ (Ilulissat Icefjord)',
        'description': 'High-resolution field photography capturing a massive calving event along the Greenland ice sheet margin, discharging tabular icebergs exceeding 80 meters in freeboard height.',
        'media_type': 'photo',
        'file_path': 'images/media/gen-jakobshavn-calving.jpg',
        
        'thumbnail_path': 'images/media/gen-jakobshavn-calving.jpg',
        'creator': 'Greenland Aerial Observation Unit',
        'credit': 'PolarScope AI Documentary Archive / CC BY 4.0 (AI-Generated Image)',
        'location': '69°13\'N, 51°06\'W (Disko Bay, Western Greenland)',
        'category_slug': 'glaciology',
        'created_at': '2026-01-12'
    },
    {
        '_id': 'media_02',
        'id': 'media_02',
        'title': 'Drone Aerial Survey: McMurdo Sound Sea Ice Margin & Station Outpost',
        'description': 'Continuous 1080p aerial survey documentation capturing pressure ridges, open tidal leads, and polar logistics operations across the Ross Island ice shelf.',
        'media_type': 'video',
        'file_path': 'videos/Drone_flying_over_Antarctic_station_1080p_20261027152010.mp4',
        'thumbnail_path': 'images/media/gen-mcmurdo-drone.jpg',
        'creator': 'Antarctic Drone Science Unit',
        'credit': 'PolarScope AI Drone Survey / NSF Integrated Polar Science (AI-Generated Thumbnail)',
        'location': '77°50\'S, 166°40\'E (Ross Island, Antarctica)',
        'category_slug': 'scientific-expeditions',
        'created_at': '2026-01-28'
    },
    {
        '_id': 'media_03',
        'id': 'media_03',
        'title': 'Weddell Seal Acoustic Vocalizations Captured via Sub-Ice Hydrophone',
        'description': 'Deep sub-ice acoustic recording at 45 meters depth beneath McMurdo fast ice, capturing characteristic frequency-modulated descending chirps, trills, and echo-ranging signals.',
        'media_type': 'audio',
        'file_path': 'audio/weddell-seal-hydrophone.wav',
        'thumbnail_path': 'images/media/gen-weddell-seal.jpg',
        'creator': 'Antarctic Bioacoustics Observatory',
        'credit': 'PolarScope AI Bioacoustics Archive / CC BY 4.0 (AI-Generated Thumbnail)',
        'location': '77°51\'S, 166°39\'E (McMurdo Sound, Antarctica)',
        'category_slug': 'polar-wildlife',
        'created_at': '2026-02-04'
    },
    {
        '_id': 'media_04',
        'id': 'media_04',
        'title': 'Icebreaker Polarstern Transecting Multi-Year Ice in Central Arctic Basin',
        'description': 'High-latitude aerial footage documenting heavy ice-breaking operations through 2-meter multi-year pack ice during the MOSAiC drift experiment.',
        'media_type': 'video',
        'file_path': 'videos/hero-drone.mp4',
        'thumbnail_path': 'images/media/gen-polarstern-icebreaker.jpg',
        'creator': 'MOSAiC Expedition Media Team',
        'credit': 'PolarScope AI Arctic Expedition Archive / AWI (AI-Generated Thumbnail)',
        'location': '85°20\'N, 134°12\'E (Central Arctic Basin)',
        'category_slug': 'scientific-expeditions',
        'created_at': '2026-02-14'
    },
    {
        '_id': 'media_05',
        'id': 'media_05',
        'title': 'Emperor Penguin Colony Fast-Ice Phenology Monitoring in Weddell Sea',
        'description': 'Field photography recording juvenile chick-rearing phenology, huddling dynamics, and sea-ice platform stability along the Riiser-Larsen Ice Shelf.',
        'media_type': 'photo',
        'file_path': 'images/media/gen-emperor-penguins.jpg',
        'thumbnail_path': 'images/media/gen-emperor-penguins.jpg',
        'creator': 'Antarctic Wildlife Biometrics Group',
        'credit': 'PolarScope AI Wildlife Archive / BAS (AI-Generated Image)',
        'location': '74°00\'S, 30°00\'W (Weddell Sea, Antarctica)',
        'category_slug': 'polar-wildlife',
        'created_at': '2026-02-28'
    },
    {
        '_id': 'media_06',
        'id': 'media_06',
        'title': 'Sub-Ice Glacial Stress Fracturing & Crevasse Booming Acoustics',
        'description': 'Hydroacoustic telemetry capturing deep low-frequency resonant booms, acoustic emissions, and brittle strain fracturing within an active outlet glacier grounding zone.',
        'media_type': 'audio',
        'file_path': 'audio/glacial-crevasse-fracture.wav',
        'thumbnail_path': 'images/media/gen-glacial-crevasse.jpg',
        'creator': 'Glaciological Acoustics Research Group',
        'credit': 'PolarScope AI Acoustic Cryosphere Archive (AI-Generated Thumbnail)',
        'location': '79°02\'N, 12°18\'E (Kongsvegen Glacier, Svalbard)',
        'category_slug': 'glaciology',
        'created_at': '2026-03-08'
    },
    {
        '_id': 'media_07',
        'id': 'media_07',
        'title': 'Zeppelin Atmospheric Observatory: Early Spring Ozone Column Sounding',
        'description': 'High-latitude lidar and greenhouse gas monitoring laboratory perched at 474 meters above sea level over Kongsfjorden, tracking long-range aerosol transport.',
        'media_type': 'photo',
        'file_path': 'images/media/gen-zeppelin-observatory.jpg',
        'thumbnail_path': 'images/media/gen-zeppelin-observatory.jpg',
        'creator': 'Svalbard Integrated Observing System',
        'credit': 'PolarScope AI Atmospheric Observatory Archive (AI-Generated Image)',
        'location': '78°55\'N, 11°56\'E (Ny-Ålesund, Spitsbergen)',
        'category_slug': 'atmospheric-science',
        'created_at': '2026-03-15'
    },
    {
        '_id': 'media_08',
        'id': 'media_08',
        'title': 'Maternal Polar Bear Tracking on Melting Summer Pack Ice',
        'description': 'Telephoto lens study documenting adult polar bear and cub movement across thinning summer leads and melt ponds in the Barents Sea.',
        'media_type': 'photo',
        'file_path': 'images/media/gen-polar-bear-tracking.jpg',
        'thumbnail_path': 'images/media/gen-polar-bear-tracking.jpg',
        'creator': 'Norwegian Polar Institute',
        'credit': 'PolarScope AI Wildlife Archive (AI-Generated Image)',
        'location': '80°10\'N, 25°30\'E (Nordaustlandet, Svalbard)',
        'category_slug': 'polar-wildlife',
        'created_at': '2026-03-24'
    },
    {
        '_id': 'media_09',
        'id': 'media_09',
        'title': 'High-Arctic Meteorological Radiosonde Launch During Polar Vortex Disruption',
        'description': 'Field meteorologists releasing helium weather balloons equipped with Vaisala RS41 radiosondes from Summit Camp at 3,216 meters elevation.',
        'media_type': 'photo',
        'file_path': 'images/media/gen-radiosonde-launch.jpg',
        'thumbnail_path': 'images/media/gen-radiosonde-launch.jpg',
        'creator': 'Greenland Environmental Observatory',
        'credit': 'PolarScope AI Atmospheric Sounding Archive (AI-Generated Image)',
        'location': '72°34\'N, 38°27\'W (Summit Camp, Greenland)',
        'category_slug': 'atmospheric-science',
        'created_at': '2026-04-03'
    },
    {
        '_id': 'media_10',
        'id': 'media_10',
        'title': 'Amundsen-Scott South Pole Station: Atmospheric Clean Air Facility',
        'description': 'Extreme-cold winterover laboratory situated at 2,835 meters elevation, measuring baseline hemispheric CO2 concentrations and cosmic microwave background.',
        'media_type': 'photo',
        'file_path': 'images/media/gen-southpole-cleanair.jpg',
        'thumbnail_path': 'images/media/gen-southpole-cleanair.jpg',
        'creator': 'United States Antarctic Program',
        'credit': 'PolarScope AI Clean Air Observatory Archive (AI-Generated Image)',
        'location': '90°00\'S (Geographic South Pole, Antarctica)',
        'category_slug': 'antarctic-research',
        'created_at': '2026-04-14'
    },
    {
        '_id': 'media_11',
        'id': 'media_11',
        'title': 'Tabular Iceberg Dissolution & Basal Melting in High Southern Seas',
        'description': 'Oceanographic expedition photography of a massive tabular iceberg undergoing thermal erosion and wave notch undercut along the Southern Ocean polar front.',
        'media_type': 'photo',
        'file_path': 'images/media/gen-tabular-iceberg.jpg',
        'thumbnail_path': 'images/media/gen-tabular-iceberg.jpg',
        'creator': 'Southern Ocean Observing System (SOOS)',
        'credit': 'PolarScope AI Oceanographic Archive (AI-Generated Image)',
        'location': '59°15\'S, 45°20\'W (Scotia Sea)',
        'category_slug': 'polar-oceans',
        'created_at': '2026-04-26'
    },
    {
        '_id': 'media_12',
        'id': 'media_12',
        'title': 'Polar Fieldwork Core Extraction on Kongsvegen Glacier Surface',
        'description': 'Expedition glaciologists operating mechanical PICO hand augers to extract firn and ice cores for isotopic oxygen-18 paleoclimate reconstructions.',
        'media_type': 'photo',
        'file_path': 'images/media/media-glacier-coring.jpg',
        'thumbnail_path': 'images/media/media-glacier-coring.jpg',
        'creator': 'Arctic Glaciology Field Team',
        'credit': 'International Arctic Science Committee',
        'location': '79°00\'N, 12°25\'E (Kongsvegen, Svalbard)',
        'category_slug': 'glaciology',
        'created_at': '2026-05-04'
    }
]


def _format_media_item(item):
    """Normalize file URLs, thumbnail URLs, display dates, and types for templates."""
    m_id = str(item.get('_id') or item.get('id') or 'media')
    item['id'] = m_id

    # Resolve primary file URL
    raw_path = item.get('file_path') or item.get('file_url') or ''
    if raw_path.startswith('http://') or raw_path.startswith('https://') or raw_path.startswith('/'):
        item['file_url'] = raw_path
    elif raw_path.startswith('img/'):
        item['file_url'] = static('images/' + raw_path[4:])
    elif raw_path:
        item['file_url'] = static(raw_path)
    else:
        item['file_url'] = static('images/hero-panorama.png')

    # Resolve thumbnail URL
    thumb_path = item.get('thumbnail_path') or item.get('thumbnail_url') or raw_path
    if thumb_path.startswith('http://') or thumb_path.startswith('https://') or thumb_path.startswith('/'):
        item['thumbnail_url'] = thumb_path
    elif thumb_path.startswith('img/'):
        item['thumbnail_url'] = static('images/' + thumb_path[4:])
    elif thumb_path:
        item['thumbnail_url'] = static(thumb_path)
    else:
        item['thumbnail_url'] = item['file_url']

    # Normalize display date and type label
    raw_type = item.get('media_type') or item.get('type') or 'photo'
    item['media_type'] = raw_type
    item['display_type'] = MEDIA_TYPE_LABELS.get(raw_type, raw_type.title())

    created = str(item.get('created_at') or '2026-03-15')
    item['display_date'] = created[:10] if len(created) >= 10 and created[:4].isdigit() else created

    return item


@login_required
def media_list(request):
    """Media archive listing."""
    media_type = request.GET.get('type', '')
    category_id = request.GET.get('category', '')
    cat_oid = to_object_id(category_id) if category_id else None

    try:
        total = MediaAssetRepository.count_published(media_type=media_type or None, category_id=cat_oid)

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

        media = MediaAssetRepository.published(skip=skip, limit=PER_PAGE, media_type=media_type or None, category_id=cat_oid)
        categories = CategoryRepository.all_sorted()
        
        # If DB returned 0 records (empty collection), use curated fallback assets
        if not media and not category_id:
            all_fallback = [dict(m) for m in FALLBACK_MEDIA]
            if media_type:
                all_fallback = [m for m in all_fallback if m.get('media_type') == media_type]
            total = len(all_fallback)
            media = all_fallback[skip:skip + PER_PAGE]
            total_pages = max(1, math.ceil(total / PER_PAGE))
            page_range = list(range(1, total_pages + 1))
    except Exception as e:
        logger.warning("Database unavailable in media_list: %s", e)
        all_fallback = [dict(m) for m in FALLBACK_MEDIA]
        if media_type:
            all_fallback = [m for m in all_fallback if m.get('media_type') == media_type]
        total = len(all_fallback)
        total_pages = 1
        page = 1
        page_range = [1]
        media = all_fallback
        categories = []

    media = [_format_media_item(m) for m in media]

    context = {
        'active_nav': 'media',
        'media_items': media,
        'categories': categories,
        'total': total,
        'selected_type': media_type,
        'selected_category': category_id,
        'media_types': MediaAssetRepository.TYPES,
        'current_page': page,
        'total_pages': total_pages,
        'page_range': page_range,
    }
    return render(request, 'media_gallery/list.html', context)


@login_required
def media_detail(request, media_id):
    """Single media asset detail page."""
    item = None
    category = None
    try:
        item = MediaAssetRepository.find_by_id(media_id)
        if item and item.get('category_id'):
            category = CategoryRepository.find_by_id(item['category_id'])
    except Exception as e:
        logger.warning("Database unavailable in media_detail: %s", e)

    if not item:
        item = next((dict(m) for m in FALLBACK_MEDIA if str(m.get('id')) == str(media_id) or str(m.get('_id')) == str(media_id)), dict(FALLBACK_MEDIA[0], id=media_id))

    item = _format_media_item(item)

    context = {
        'active_nav': 'media',
        'item': item,
        'category': category,
    }
    return render(request, 'media_gallery/detail.html', context)
