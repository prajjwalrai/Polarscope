"""
Database Seeder for Polar Science Portal.
Populates initial categories, scientific resources, articles, media assets, news, and admin user.
Usage: python -m database.seed
"""
import os
import django
from datetime import datetime, timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from database.repositories.users import UserRepository
from database.repositories.content import (
    CategoryRepository, ResourceRepository, ArticleRepository,
    MediaAssetRepository, NewsRepository, AuditLogRepository
)
from database.connection import get_db

def run_seed():
    db = get_db()
    print("Beginning database seeding for Polar Science Portal...")

    # 1. Admin & Scientist Users
    admin = UserRepository.find_by_email('admin@polarportal.org')
    if not admin:
        admin_id = UserRepository.create_user(
            username='polar_admin',
            email='admin@polarportal.org',
            password='adminpassword123',
            display_name='Polar Science Administrator',
            role='admin'
        )
        print(" Created Admin account: admin@polarportal.org / adminpassword123")
    else:
        admin_id = admin['_id']

    researcher = UserRepository.find_by_email('scientist@polarportal.org')
    if not researcher:
        res_id = UserRepository.create_user(
            username='dr_vance',
            email='scientist@polarportal.org',
            password='polarresearch2026',
            display_name='Dr. Eleanor Vance',
            role='user'
        )
        print(" Created Researcher account: scientist@polarportal.org / polarresearch2026")

    # 2. Categories
    categories_data = [
        {
            'slug': 'glaciology',
            'name': 'Glaciology & Ice Sheets',
            'description': 'Dynamics of polar ice sheets, subglacial lakes, ice shelves, and global sea-level projections.'
        },
        {
            'slug': 'climate-science',
            'name': 'Climate Science & Ice Cores',
            'description': 'Paleoclimate records from deep ice cores, atmospheric gas tracking, and warming simulations.'
        },
        {
            'slug': 'polar-oceans',
            'name': 'Polar Oceanography',
            'description': 'Circumpolar deep water formation, thermohaline circulation, and ocean-ice shelf interactions.'
        },
        {
            'slug': 'arctic-research',
            'name': 'Arctic Systems & Sea Ice',
            'description': 'Multi-year sea ice monitoring, permafrost thaw dynamics, and Arctic atmospheric telemetry.'
        },
        {
            'slug': 'antarctic-research',
            'name': 'Antarctic Continental Operations',
            'description': 'East and West Antarctic geological surveys, interior station logistics, and astronomy.'
        },
        {
            'slug': 'polar-wildlife',
            'name': 'Ecology & Marine Biology',
            'description': 'Benthic fauna, krill biomass distribution, seabird colonies, and trophic web shifts.'
        },
        {
            'slug': 'atmospheric-science',
            'name': 'Atmospheric Chemistry & Aurora',
            'description': 'Stratospheric ozone observations, aerosol deposition, and space weather interactions.'
        },
        {
            'slug': 'scientific-expeditions',
            'name': 'Scientific Expeditions & Logistics',
            'description': 'Icebreaker voyages, autonomous sub-ice gliders, airborne radar surveys, and drilling camps.'
        }
    ]

    cat_map = {}
    for c in categories_data:
        existing = CategoryRepository.find_by_slug(c['slug'])
        if not existing:
            cid = CategoryRepository.insert(c)
            cat_map[c['slug']] = cid
        else:
            cat_map[c['slug']] = existing['_id']
    print(f" Ensured {len(cat_map)} scientific categories.")

    # 3. Resources (Papers, Datasets, Reports)
    resources_data = [
        [
            # =========================================================================
            # 1. DATASETS (7 Distinct Images)
            # =========================================================================
            {
                'title': 'Pan-Arctic Sea Ice Thickness and Volume Records (CryoSat-2 / ICESat-2, 2010–2026)',
                'abstract': 'Monthly gridded polar sea ice thickness and freeboard anomalies across the Arctic Ocean Basin derived from synchronized radar (SIRAL) and spaceborne laser altimetry (ATLAS), tracking multi-year ice volume decline and seasonal thinning rates.',
                'authors': 'Dr. R. Tilling, Dr. A. Petty, NASA / ESA CryoSat Science Team',
                'resource_type': 'dataset',
                'status': 'published',
                'doi': '10.5067/8S23J02967',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '184.2 MB (NetCDF4 / GeoTIFF)',
                'image': 'images/resources/ds-01-cryosat-ice.jpg',
                'published_at': '2026-03-28T14:00:00Z',
                'created_at': '2026-03-28T14:00:00Z'
            },
            {
                'title': 'Greenland Ice Sheet Velocity and Terminus Retreat (Sentinel-1 / Landsat-8)',
                'abstract': 'Comprehensive annual ice velocity mosaics for all fast-flowing Greenland outlet glaciers (Jakobshavn, Helheim, Petermann) measured with radar speckle tracking and offset feature tracking.',
                'authors': 'Dr. I. Joughin, Polar Ice Velocity Mapping Working Group',
                'resource_type': 'dataset',
                'status': 'published',
                'doi': '10.5067/146059G8H847',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '92.4 MB (HDF5 / NetCDF)',
                'image': 'images/resources/ds-02-greenland-glacier.jpg',
                'published_at': '2026-02-20T10:00:00Z',
                'created_at': '2026-02-20T10:00:00Z'
            },
            {
                'title': 'Arctic Ocean Basin Hydrographic CTD and Geochemical Profiles (MOSAiC Expedition 2019–2021)',
                'abstract': 'Full-depth ocean salinity, temperature, oxygen isotopes, and nutrient profiles acquired along the transpolar drift of the RV Polarstern across the central Arctic Basin.',
                'authors': 'MOSAiC Oceanography Team, Alfred Wegener Institute (AWI) & PANGAEA',
                'resource_type': 'dataset',
                'status': 'published',
                'doi': '10.1594/PANGAEA.931215',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '148.6 MB (ASCII / NetCDF)',
                'image': 'images/resources/ds-03-mosaic-ctd.jpg',
                'published_at': '2025-11-14T08:30:00Z',
                'created_at': '2025-11-14T08:30:00Z'
            },
            {
                'title': 'Circumpolar Active Layer and Ground Thermal Monitoring Network (CALM / GTN-P 1990–2025)',
                'abstract': 'Standardized active layer thaw depth measurements and borehole temperature time series recorded at over 260 monitoring stations across northern Canada, Alaska, Siberia, and Svalbard.',
                'authors': 'Global Terrestrial Network for Permafrost (GTN-P) & NSIDC',
                'resource_type': 'dataset',
                'status': 'published',
                'doi': '10.5067/CALM-GTNP-2025',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '68.3 MB (CSV / GeoPackage)',
                'image': 'images/resources/ds-04-permafrost-borehole.jpg',
                'published_at': '2025-08-19T12:00:00Z',
                'created_at': '2025-08-19T12:00:00Z'
            },
            {
                'title': 'Circumpolar Arctic Vegetation Phenology and NDVI Trends (MODIS / Sentinel-2, 2000–2025)',
                'abstract': '25-year time-series of Normalized Difference Vegetation Index (NDVI) anomalies documenting the greening and browning transitions of the circumpolar Arctic tundra biome.',
                'authors': 'Dr. H. Epstein, Arctic Tundra Greenness Consortium & NASA ABoVE',
                'resource_type': 'dataset',
                'status': 'published',
                'doi': '10.3334/ORNLDAAC/1842',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '312.0 MB (GeoTIFF / Cloud-Optimized)',
                'image': 'images/resources/ds-05-arctic-vegetation.jpg',
                'published_at': '2025-05-10T15:45:00Z',
                'created_at': '2025-05-10T15:45:00Z'
            },
            {
                'title': 'Beaufort Gyre Freshwater Content and Sea Surface Dynamic Topography (1995–2025)',
                'abstract': 'Moored hydrographic telemetry, bottom pressure sensors, and satellite altimetry documenting the decadal accumulation and halocline stabilization of liquid freshwater in the Canada Basin.',
                'authors': 'Dr. A. Proshutinsky, Woods Hole Oceanographic Institution (WHOI)',
                'resource_type': 'dataset',
                'status': 'published',
                'doi': '10.5067/BG-FWC-2025',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '115.4 MB (NetCDF4 / CSV)',
                'image': 'images/resources/ds-06-beaufort-gyre.jpg',
                'published_at': '2025-03-05T09:15:00Z',
                'created_at': '2025-03-05T09:15:00Z'
            },
            {
                'title': 'Arctic Atmospheric Sounding and Radiosonde Profiling Archive (Ny-Ålesund / Alert / Summit, 2015–2026)',
                'abstract': 'High-resolution daily thermodynamic soundings capturing tropospheric inversion layers, Arctic haze layers, and stratospheric polar vortex boundary temperatures across 3 high-latitude observatories.',
                'authors': 'International Arctic Atmospheric Observatory Network (IAAON)',
                'resource_type': 'dataset',
                'status': 'published',
                'doi': '10.1594/PANGAEA.942110',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '74.8 MB (NetCDF / ASCII)',
                'image': 'images/resources/ds-07-radiosonde-sounding.jpg',
                'published_at': '2025-01-18T14:00:00Z',
                'created_at': '2025-01-18T14:00:00Z'
            },
    
            # =========================================================================
            # 2. RESEARCH PAPERS (7 Distinct Images)
            # =========================================================================
            {
                'title': 'Permafrost Carbon Feedback: Airborne Infrared and Flux Chamber Transects in Eastern Siberia',
                'abstract': 'Synthesis of three summer seasons measuring methane ebullition and thermokarst subsidence across the Lena River delta. Estimates annual isotopic ratios indicating thermogenic vs biogenic methane outgassing under accelerated permafrost degradation.',
                'authors': 'Dr. M. Sverdrup, Dr. O. Chernova, Circumpolar Flux Network',
                'resource_type': 'paper',
                'status': 'published',
                'doi': '10.1088/1748-9326/ad2891',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '12.6 MB (PDF + GIS Layers)',
                'image': 'images/resources/pr-01-methane-flux.jpg',
                'published_at': '2026-03-11T09:00:00Z',
                'created_at': '2026-03-11T09:00:00Z'
            },
            {
                'title': 'Arctic Amplification Mechanisms and Mid-Latitude Atmospheric Blocking Patterns',
                'abstract': 'Empirical and numerical investigation into how enhanced Arctic boundary layer heating weakens the polar jet stream, inducing persistent Rossby wave meanders and extreme winter weather events across Eurasia and North America.',
                'authors': 'Dr. K. Overland, Dr. J. Francis, Polar Meteorology Collaborative',
                'resource_type': 'paper',
                'status': 'published',
                'doi': '10.1038/s41558-022-01539-7',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '4.8 MB (PDF)',
                'image': 'images/resources/pr-02-polar-vortex.jpg',
                'published_at': '2026-01-18T10:00:00Z',
                'created_at': '2026-01-18T10:00:00Z'
            },
            {
                'title': 'Accelerated Inflow of Atlantic Water Drives Basal Melting of Svalbard Tidewater Glaciers',
                'abstract': 'Moored acoustic Doppler current profilers in Kongsfjorden reveal pulsed intrusions of transformed Atlantic Water accelerating ice calving and terminus submarine melt rates by 35% over the past decade.',
                'authors': 'Dr. S. Falk-Petersen, Dr. C. Lydersen, Norwegian Polar Institute',
                'resource_type': 'paper',
                'status': 'published',
                'doi': '10.1029/2023JC020412',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '6.4 MB (PDF)',
                'image': 'images/resources/pr-03-atlantic-water.jpg',
                'published_at': '2025-10-04T11:15:00Z',
                'created_at': '2025-10-04T11:15:00Z'
            },
            {
                'title': 'Trophic Mismatches and Shifting Caloric Budgets in Arctic Marine Apex Predators',
                'abstract': 'Long-term GPS tracking and bioenergetic modeling of Beaufort Sea polar bears demonstrating increased foraging energetics and dietary shifts towards open-water seal species as pack ice retreat accelerates.',
                'authors': 'Dr. A. Derocher, Dr. I. Stirling, Polar Ecology Working Group',
                'resource_type': 'paper',
                'status': 'published',
                'doi': '10.1111/gcb.16854',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '8.2 MB (PDF)',
                'image': 'images/resources/pr-04-polar-bear-seaice.jpg',
                'published_at': '2025-07-22T14:20:00Z',
                'created_at': '2025-07-22T14:20:00Z'
            },
            {
                'title': 'Atmospheric River Intrusions Trigger Rapid Winter Sea Ice Loss Events in the Barents Sea',
                'abstract': 'Satellite radiometer and dropsonde analysis showing intense episodic moisture plumes causing surface thermal radiation spikes, preventing winter refreezing across the high-latitude marginal ice zone.',
                'authors': 'Dr. L. Koenig, Dr. P. Taylor, Arctic Atmospheric Research Consortium',
                'resource_type': 'paper',
                'status': 'published',
                'doi': '10.1038/s41467-023-41289-w',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '5.1 MB (PDF)',
                'image': 'images/resources/pr-05-atmospheric-river.jpg',
                'published_at': '2025-04-02T09:40:00Z',
                'created_at': '2025-04-02T09:40:00Z'
            },
            {
                'title': 'Methane Ebullition Dynamics from Thawing Subsea Permafrost on the Laptev Sea Shelf',
                'abstract': 'Sonar imagery, water column acoustic backscatter, and isotopic sampling indicating sustained bubbling of subsea permafrost gas hydrates into shallow Arctic shelf waters.',
                'authors': 'Dr. N. Shakhova, Dr. I. Semiletov, International Siberian Shelf Study',
                'resource_type': 'paper',
                'status': 'published',
                'doi': '10.1038/s41561-024-01388-z',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '9.7 MB (PDF)',
                'image': 'images/resources/pr-06-subsea-methane.jpg',
                'published_at': '2024-12-14T11:00:00Z',
                'created_at': '2024-12-14T11:00:00Z'
            },
            {
                'title': 'Snowpack Metamorphism and Microwave Emission Modeling Across Greenland Percolation Facies',
                'abstract': 'Field snow pit micro-tomography and satellite passive microwave radiometry constraining refreezing ice lenses and meltwater retention within the firn aquifer matrix.',
                'authors': 'Dr. M. Tedesco, Dr. L. Fettweis, Greenland Surface Mass Balance Group',
                'resource_type': 'paper',
                'status': 'published',
                'doi': '10.5194/tc-18-2195-2024',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '7.3 MB (PDF)',
                'image': 'images/resources/pr-07-snow-stratigraphy.jpg',
                'published_at': '2024-09-08T15:30:00Z',
                'created_at': '2024-09-08T15:30:00Z'
            },
    
            # =========================================================================
            # 3. REPORTS (7 Distinct Images)
            # =========================================================================
            {
                'title': 'State of the Arctic Climate 2024: Synthesis of Circumpolar Indicators',
                'abstract': 'An annual consensus assessment of key climate indicators in the Arctic region, documenting continuous surface air warming, shrinking summer sea ice extent, rapid coastal erosion, and expanding tundra shrubification.',
                'authors': 'NOAA Arctic Research Program & Circumpolar Arctic Council Working Group',
                'resource_type': 'report',
                'status': 'published',
                'doi': '10.25923/7949-a035',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '8.4 MB (PDF)',
                'image': 'images/resources/rp-01-arctic-climate.jpg',
                'published_at': '2025-02-14T11:00:00Z',
                'created_at': '2025-02-14T11:00:00Z'
            },
            {
                'title': 'AMAP Arctic Ocean Acidification and Marine Ecosystem Vulnerability Assessment',
                'abstract': 'Comprehensive ministerial report documenting aragonite under-saturation across the Beaufort, Chukchi, and Barents Seas driven by low-temperature cold water CO2 absorption and sea ice melt freshwater pulses.',
                'authors': 'Arctic Monitoring and Assessment Programme (AMAP) Marine Expert Group',
                'resource_type': 'report',
                'status': 'published',
                'doi': '10.5281/zenodo.7821940',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '16.5 MB (PDF)',
                'image': 'images/resources/rp-02-ocean-acidification.jpg',
                'published_at': '2025-09-30T13:30:00Z',
                'created_at': '2025-09-30T13:30:00Z'
            },
            {
                'title': 'Arctic Human Development Report III: Regional Transitions, Demographics and Infrastructure',
                'abstract': 'Multi-disciplinary evaluation of socioeconomic resilience, permafrost thaw impacts on northern civic infrastructure, clean energy transitions, and healthcare delivery in isolated Arctic communities.',
                'authors': 'Stefansson Arctic Institute & Sustainable Development Working Group (SDWG)',
                'resource_type': 'report',
                'status': 'published',
                'doi': '10.6027/Nord2024-001',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '19.2 MB (PDF)',
                'image': 'images/resources/rp-03-arctic-settlement.jpg',
                'published_at': '2025-06-18T10:15:00Z',
                'created_at': '2025-06-18T10:15:00Z'
            },
            {
                'title': 'Circumpolar Biodiversity Monitoring Program: Arctic Terrestrial Assessment',
                'abstract': 'Benchmark census on high-latitude fauna, documenting caribou herd migration disruptions, arthropod assemblage northward shifts, and wetland degradation across the circumpolar north.',
                'authors': 'Conservation of Arctic Flora and Fauna (CAFF) & Arctic Council',
                'resource_type': 'report',
                'status': 'published',
                'doi': '10.25607/OBP-1845',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '22.1 MB (PDF)',
                'image': 'images/resources/rp-04-muskoxen-biodiversity.jpg',
                'published_at': '2025-03-12T16:00:00Z',
                'created_at': '2025-03-12T16:00:00Z'
            },
            {
                'title': 'Arctic Shipping Traffic and Environmental Risk Report (PAME 2025)',
                'abstract': 'Comprehensive spatial density analysis of maritime traffic through the Northern Sea Route and Northwest Passage, including black carbon deposition rates and underwater acoustic footprint modeling.',
                'authors': 'Protection of the Arctic Marine Environment (PAME) Working Group',
                'resource_type': 'report',
                'status': 'published',
                'doi': '10.5281/zenodo.10048291',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '11.7 MB (PDF)',
                'image': 'images/resources/rp-05-arctic-shipping.jpg',
                'published_at': '2025-01-29T11:45:00Z',
                'created_at': '2025-01-29T11:45:00Z'
            },
            {
                'title': 'Arctic Wildfire Regimes and Black Carbon Deposition on Glacial Surfaces',
                'abstract': 'Evaluation of intensifying high-latitude boreal wildfire seasons, quantifying aerosol transport and albedo reduction over the Greenland ice sheet and Arctic sea ice floes.',
                'authors': 'AMAP Climate Expert Group & European Environment Agency',
                'resource_type': 'report',
                'status': 'published',
                'doi': '10.5281/zenodo.8923410',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '14.3 MB (PDF)',
                'image': 'images/resources/rp-06-wildfire-black-carbon.jpg',
                'published_at': '2024-11-05T08:30:00Z',
                'created_at': '2024-11-05T08:30:00Z'
            },
            {
                'title': 'Emergency Preparedness and Maritime Environmental Response in Polar Waters (EPPR 2025)',
                'abstract': 'Comprehensive circumpolar operational assessment of oil spill containment capabilities in ice-infested waters, heavy fuel oil ban implementations, and remote community rescue logistics.',
                'authors': 'Emergency Prevention, Preparedness and Response (EPPR) Working Group',
                'resource_type': 'report',
                'status': 'published',
                'doi': '10.5281/zenodo.10428711',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '13.8 MB (PDF)',
                'image': 'images/resources/rp-07-polar-emergency.jpg',
                'published_at': '2024-08-22T14:10:00Z',
                'created_at': '2024-08-22T14:10:00Z'
            },
    
            # =========================================================================
            # 4. FIELD GUIDES (7 Distinct Images)
            # =========================================================================
            {
                'title': 'Polar Observation Field Guide v2.0: Practical Handbook for Arctic Field Scientists',
                'abstract': 'Practical guide for conducting fieldwork in Arctic and sub-Arctic research stations: cryogenic equipment handling, polar bear deterrence safety protocols, sea-ice traverse assessments, and community engagement protocols.',
                'authors': 'INTERACT Station Managers Forum & International Arctic Science Committee (IASC)',
                'resource_type': 'field_guide',
                'status': 'published',
                'doi': '10.2312/interact.2024.002',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '5.2 MB (PDF)',
                'image': 'images/resources/fg-01-polar-fieldwork.jpg',
                'published_at': '2024-11-20T10:00:00Z',
                'created_at': '2024-11-20T10:00:00Z'
            },
            {
                'title': 'Borehole Permafrost Thermal Monitoring Protocol and Soil Core Preservation Manual',
                'abstract': 'Standardized operational procedures for deep permafrost thermistor cable installations, zero-curtain duration calculations, and cryostratigraphic sample preservation under sub-zero field logistics.',
                'authors': 'Global Terrestrial Network for Permafrost (GTN-P) & Circumpolar Active Layer Network',
                'resource_type': 'field_guide',
                'status': 'published',
                'doi': '10.5194/tc-16-3245-2022',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '7.9 MB (PDF Guide)',
                'image': 'images/resources/fg-02-permafrost-soil-core.jpg',
                'published_at': '2024-10-15T09:00:00Z',
                'created_at': '2024-10-15T09:00:00Z'
            },
            {
                'title': 'Arctic Sea Ice Surface Radiation & Albedo Field Measurement Protocols',
                'abstract': 'Operational calibration and deployment handbook for spectral radiometers, pyranometers, and drone-mounted surface reflectance mapping over snow, bare ice, and melt ponds.',
                'authors': 'Dr. D. Perovich, MOSAiC Ice Physics Team & CRREL',
                'resource_type': 'field_guide',
                'status': 'published',
                'doi': '10.21236/ADA628104',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '6.3 MB (PDF)',
                'image': 'images/resources/fg-03-albedo-radiation.jpg',
                'published_at': '2024-06-25T13:20:00Z',
                'created_at': '2024-06-25T13:20:00Z'
            },
            {
                'title': 'Safety & Survival Guidelines for High-Latitude Glaciological Expeditions',
                'abstract': 'Essential field handbook covering crevasse rescue techniques, emergency cold-weather sheltering, satellite telemetry distress communication, and extreme wind survival protocols on ice caps.',
                'authors': 'Arctic Logistics & Expedition Safety Commission (ALESC)',
                'resource_type': 'field_guide',
                'status': 'published',
                'doi': '10.5281/zenodo.6948201',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '4.5 MB (Field Pocket Guide)',
                'image': 'images/resources/fg-04-glacier-safety.jpg',
                'published_at': '2024-04-10T08:00:00Z',
                'created_at': '2024-04-10T08:00:00Z'
            },
            {
                'title': 'Circumpolar Arctic Plant Specimen Collection & Herbarium Sampling Protocol',
                'abstract': 'Step-by-step botanical voucher collection, silica gel tissue desiccation for genomic sequencing, GPS georeferencing, and indigenous land consent protocols across Arctic tundra habitats.',
                'authors': 'Arctic Flora Network & International Association for Plant Taxonomy',
                'resource_type': 'field_guide',
                'status': 'published',
                'doi': '10.12705/afn.2023.01',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '5.8 MB (PDF + Checklist)',
                'image': 'images/resources/fg-05-botanical-herbarium.jpg',
                'published_at': '2024-02-17T11:30:00Z',
                'created_at': '2024-02-17T11:30:00Z'
            },
            {
                'title': 'Winter Snow Water Equivalent (SWE) Core Profiling and Pit Chemistry Manual',
                'abstract': 'Standard operational field methodology for snow cutter calibration, stratigraphy grain classification, micro-penetrometer measurements, and non-destructive SWE density profiling.',
                'authors': 'Dr. M. Sturm, Cold Regions Research and Engineering Laboratory (CRREL)',
                'resource_type': 'field_guide',
                'status': 'published',
                'doi': '10.21236/ADA591204',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '6.1 MB (PDF Manual)',
                'image': 'images/resources/fg-06-snow-swe-coring.jpg',
                'published_at': '2023-11-19T09:00:00Z',
                'created_at': '2023-11-19T09:00:00Z'
            },
            {
                'title': 'Small Boat Operations and Oceanographic Mooring Rigging in Ice-Strewn Waters',
                'abstract': 'Practical rigging instructions for acoustic releases, sub-surface syntactic foam buoyancy packages, tether tension monitors, and Zodiac maneuvering in marginal ice drift.',
                'authors': 'Arctic Marine Operations Steering Committee & University of Alaska Fairbanks',
                'resource_type': 'field_guide',
                'status': 'published',
                'doi': '10.25607/OBP-1922',
                'category_id': cat_map.get('arctic-research'),
                'file_size': '8.5 MB (Illustrated Field Manual)',
                'image': 'images/resources/fg-07-zodiac-ice-boat.jpg',
                'published_at': '2023-08-14T13:45:00Z',
                'created_at': '2023-08-14T13:45:00Z'
            }
        ]
    ]


    for r in resources_data:
        if ResourceRepository.count({'title': r['title']}) == 0:
            ResourceRepository.insert(r)
    print(f" Ensured published research resources.")

    # 4. Science Articles (Outreach)
    articles_data = [
        {
            'title': 'Beneath Two Miles of Ice: What Ancient Air Tells Us About the Next Century',
            'summary': 'By extracting millimeter-wide atmospheric bubbles trapped inside Antarctic ice cores for over eight hundred thousand years, paleoclimatologists reconstruct the exact gas composition of Earth’s prehistoric atmosphere.',
            'body': """The air we breathe today contains roughly 425 parts per million of carbon dioxide. For nearly a million years before the dawn of industrial mechanization, atmospheric CO2 fluctuated cleanly within a strict natural corridor between 180 and 280 parts per million.\n\nWe know this not through mathematical conjecture or climate approximations, but because we possess physical canisters of ancient air.\n\nAt EPICA Dome C and the Vostok Drilling Project in East Antarctica, scientific teams operate mechanical drills encased inside underground ice trenches where ambient temperatures hover around minus 50 degrees Celsius. Each cylindrical meter of extracted ice represents millennia of compacted snow. As snowflakes settled on the continental plateau, the spaces between ice crystals became sealed off by the weight of subsequent snowfalls, entombing air bubbles that remain chemically pristine.\n\nAnalyzing these microscopic pockets requires laser spectroscopy and continuous melter heads that vaporize the ice while channeling liberated gases straight into mass spectrometers. The resulting data records demonstrate an unequivocal, synchronous correlation between carbon dioxide concentrations and planetary surface temperature across eight successive ice age cycles.""",
            'author': 'Dr. Marianne Lindqvist',
            'reading_time': 7,
            'tag': 'Deep Field Science',
            'status': 'published',
            'category_id': cat_map.get('climate-science'),
            'published_at': '2026-02-18T11:00:00Z',
            'created_at': '2026-02-18T11:00:00Z'
        },
        {
            'title': 'The Thwaites Cavity: Mapping the Sub-Ice Seafloor With Uncrewed Submersibles',
            'summary': 'Autonomous underwater vehicles navigating beneath the floating terminus of West Antarctica’s most vulnerable glacier reveal unexpected ocean warming channels driving grounding-line retreat.',
            'body': """Thwaites Glacier in West Antarctica spans an area roughly equivalent to the island of Great Britain. Grounded on bedrock that slopes deeply downward toward the interior of the continent, it is susceptible to marine ice sheet instability.\n\nUntil recently, the zone where the glacier detaches from bedrock and begins to float—the grounding line—was completely inaccessible to direct observation. Standard satellite radar cannot peer beneath thousands of feet of solid glacial ice and sea water.\n\nDuring the recent austral summer expedition, oceanographers deployed autonomous submersibles equipped with multibeam bathymetric sonars through 600-meter-deep hot-water boreholes. Swimming autonomously beneath the ice shelf for 14 hours, the submersible mapped intricate transverse ridges etched into the seafloor, proving that warm circumpolar deep water is actively circulating into previously sheltered glacial cavities.""",
            'author': 'Dr. Kieran O’Connor',
            'reading_time': 6,
            'tag': 'Robotic Exploration',
            'status': 'published',
            'category_id': cat_map.get('glaciology'),
            'published_at': '2026-03-02T09:30:00Z',
            'created_at': '2026-03-02T09:30:00Z'
        },
        {
            'title': 'The Midnight Canopy: Ozone Recovery Trends Over Halley Research Station',
            'summary': 'Forty years after the landmark discovery of the Antarctic ozone hole, continuous Dobson spectrophotometer measurements confirm the ongoing healing of the polar stratosphere.',
            'body': """In May 1985, researchers Joe Farman, Brian Gardiner, and Jonathan Shanklin published observations from Halley Bay that alerted the world to the precipitous seasonal depletion of stratospheric ozone. Their findings catalysed the Montreal Protocol, arguably the most successful international environmental treaty in history.\n\nToday, automated atmospheric sondes launched daily into the polar vortex above Halley Station demonstrate consistent, measurable recovery. Column ozone levels during the spring minimum have begun stabilizing, with atmospheric projections indicating a return to pre-1980 baseline concentrations over the next three decades.""",
            'author': 'Dr. Sarah Jenkins',
            'reading_time': 5,
            'tag': 'Atmospheric Physics',
            'status': 'published',
            'category_id': cat_map.get('atmospheric-science'),
            'published_at': '2026-03-15T14:00:00Z',
            'created_at': '2026-03-15T14:00:00Z'
        }
    ]

    for a in articles_data:
        if ArticleRepository.count({'title': a['title']}) == 0:
            ArticleRepository.insert(a)
    print(f" Ensured published science articles.")

    # 5. Media Assets
    media_data = [
        {
            'title': 'Glacial Calving Event at Jakobshavn Isbræ (Ilulissat Icefjord)',
            'description': 'High-resolution time-lapse photography capturing a massive calving event along the Greenland ice sheet margin, releasing tabular icebergs exceeding 80 meters in freeboard height.',
            'media_type': 'photo',
            'file_path': 'images/stations/station-summit-greenland.jpg',
            'creator': 'Greenland Aerial Observation Unit',
            'credit': 'Polar Science Media Archive / CC BY 4.0',
            'location': '69°13\'N, 51°06\'W (Disko Bay, Western Greenland)',
            'status': 'published',
            'category_id': cat_map.get('glaciology'),
            'created_at': '2026-01-12T10:00:00Z'
        },
        {
            'title': 'Drone Flyover Across McMurdo Sound & Antarctic Sea Ice Margin',
            'description': 'High-definition 1080p aerial survey documentation capturing ice pressure ridges, leads, and operational field logistics over coastal Antarctica.',
            'media_type': 'video',
            'file_path': 'videos/Drone_flying_over_Antarctic_station_1080p_20261027152010.mp4',
            'thumbnail_path': 'images/station-mcmurdo.jpg',
            'creator': 'Antarctic Drone Science Unit',
            'credit': 'NSF / Integrated Polar Science',
            'location': '77°50\'S, 166°40\'E (Ross Island, Antarctica)',
            'status': 'published',
            'category_id': cat_map.get('scientific-expeditions'),
            'created_at': '2026-01-28T14:00:00Z'
        },
        {
            'title': 'Research Vessel Icebreaker Navigating Heavy Arctic Pack Ice',
            'description': '4K cinematography of an icebreaker cutting continuous channels through 2-meter-thick multi-year floes during winter scientific transects.',
            'media_type': 'video',
            'file_path': 'videos/hero-drone.mp4',
            'thumbnail_path': 'images/res-icebreaker.jpg',
            'creator': 'MOSAiC Expedition Media Team',
            'credit': 'AWI / Polar Science Portal',
            'location': '85°20\'N, 134°12\'E (Central Arctic Basin)',
            'status': 'published',
            'category_id': cat_map.get('scientific-expeditions'),
            'created_at': '2026-02-14T11:20:00Z'
        },
        {
            'title': 'Emperor Penguin Colony Fast-Ice Phenology Monitoring',
            'description': 'Close-range telephoto documentation of adult and juvenile emperor penguins adapting to late-season sea-ice breakup in the Weddell Sea.',
            'media_type': 'photo',
            'file_path': 'images/media-emperor-penguins.jpg',
            'creator': 'Antarctic Wildlife Biometrics Group',
            'credit': 'British Antarctic Survey Archive',
            'location': '74°00\'S, 30°00\'W (Weddell Sea, Antarctica)',
            'status': 'published',
            'category_id': cat_map.get('polar-wildlife'),
            'created_at': '2026-02-28T09:00:00Z'
        },
        {
            'title': 'Ny-Ålesund International Atmospheric & Arctic Marine Observatory',
            'description': 'High-latitude atmospheric monitoring station overlooking Kongsfjorden, equipped with lidar columns, greenhouse gas inlets, and solar trackers.',
            'media_type': 'photo',
            'file_path': 'images/stations/station-ny-alesund.jpg',
            'creator': 'Svalbard Integrated Observing System',
            'credit': 'SIOS / PolarScope Archive',
            'location': '78°55\'N, 11°56\'E (Ny-Ålesund, Spitsbergen)',
            'status': 'published',
            'category_id': cat_map.get('atmospheric-science'),
            'created_at': '2026-03-05T13:40:00Z'
        },
        {
            'title': 'Polar Bear Habitat and Hunting Corridors on Drifting Pack Ice',
            'description': 'Field photography recording maternal polar bear tracking along freeze-up ice edges in the Svalbard Archipelago.',
            'media_type': 'photo',
            'file_path': 'images/pub-polar-bears.jpg',
            'creator': 'Norwegian Polar Institute',
            'credit': 'NPI Observational Science',
            'location': '80°10\'N, 25°30\'E (Nordaustlandet, Svalbard)',
            'status': 'published',
            'category_id': cat_map.get('polar-wildlife'),
            'created_at': '2026-03-15T16:15:00Z'
        },
        {
            'title': 'Canadian High Arctic Research Station (CHARS) Permafrost Array',
            'description': 'Panoramic view of the Cambridge Bay field laboratory and automated eddy-covariance towers monitoring greenhouse gas fluxes.',
            'media_type': 'photo',
            'file_path': 'images/stations/station-chars-canada.jpg',
            'creator': 'Polar Knowledge Canada',
            'credit': 'POLAR Canada / CC BY 4.0',
            'location': '69°07\'N, 105°03\'W (Cambridge Bay, Nunavut)',
            'status': 'published',
            'category_id': cat_map.get('climate-science'),
            'created_at': '2026-03-22T08:30:00Z'
        },
        {
            'title': 'Toolik Field Station Tundra Ecosystem Warming Chambers',
            'description': 'Long-term ecological research (LTER) experimental greenhouses measuring shrubification and active-layer deepening on the North Slope.',
            'media_type': 'photo',
            'file_path': 'images/stations/station-toolik-alaska.jpg',
            'creator': 'Institute of Arctic Biology',
            'credit': 'University of Alaska Fairbanks',
            'location': '68°38\'N, 149°36\'W (North Slope, Alaska)',
            'status': 'published',
            'category_id': cat_map.get('climate-science'),
            'created_at': '2026-04-02T11:00:00Z'
        },
        {
            'title': 'Rothera Research Station & Adelaide Island Glacial Ramp',
            'description': 'Runway, marine biology labs, and Dash-7 aviation logistics hub supporting international polar science on the Antarctic Peninsula.',
            'media_type': 'photo',
            'file_path': 'images/station-rothera.jpg',
            'creator': 'British Antarctic Survey Operations',
            'credit': 'BAS Media Unit',
            'location': '67°34\'S, 68°08\'W (Adelaide Island, Antarctica)',
            'status': 'published',
            'category_id': cat_map.get('antarctic-research'),
            'created_at': '2026-04-12T17:20:00Z'
        },
        {
            'title': 'Amundsen-Scott South Pole Station Atmospheric Clean Air Facility',
            'description': 'Extreme-cold winterover installation situated at 2,835 meters elevation, measuring baseline hemispheric CO2 concentrations and cosmic microwave background.',
            'media_type': 'photo',
            'file_path': 'images/station-south-pole.jpg',
            'creator': 'United States Antarctic Program',
            'credit': 'USAP / National Science Foundation',
            'location': '90°00\'S (Geographic South Pole, Antarctica)',
            'status': 'published',
            'category_id': cat_map.get('atmospheric-science'),
            'created_at': '2026-04-20T12:00:00Z'
        },
        {
            'title': 'Tabular Iceberg Dissolution & Basal Melting in High Seas',
            'description': 'Marine expedition photography of an oceanic tabular iceberg drifting northward past the Southern Ocean polar front.',
            'media_type': 'photo',
            'file_path': 'images/news-iceberg.jpg',
            'creator': 'Southern Ocean Observing System (SOOS)',
            'credit': 'SOOS Open Science Archive',
            'location': '59°15\'S, 45°20\'W (Scotia Sea)',
            'status': 'published',
            'category_id': cat_map.get('polar-oceans'),
            'created_at': '2026-04-29T10:45:00Z'
        },
        {
            'title': 'Sub-Ice Hydrophone Audio Recording: Underwater Glacial Fracturing',
            'description': 'Continuous acoustic recording captured via deep hydrophone mooring listening to thermal stress cracking inside an active glacier grounding line.',
            'media_type': 'audio',
            'file_path': 'videos/hero-drone.mp4',
            'thumbnail_path': 'images/news-glacier.jpg',
            'creator': 'Polar Marine Bioacoustics Network',
            'credit': 'Antarctic Ocean Acoustics',
            'location': '77°50\'S, 166°40\'E (McMurdo Sound)',
            'status': 'published',
            'category_id': cat_map.get('glaciology'),
            'created_at': '2026-05-08T14:15:00Z'
        }
    ]

    for m in media_data:
        existing = MediaAssetRepository.find_one({'title': m['title']})
        if not existing:
            MediaAssetRepository.insert(m)
        else:
            MediaAssetRepository.update_by_id(existing['_id'], m)
    print(f" Ensured expedition media archive assets.")

    # 6. News & Bulletins
    news_data = [
        {
            'title': 'Deep-Drilling Campaign Reaches 3,000-Meter Target at Little Dome C',
            'summary': 'The Beyond EPICA consortium announces successful retrieval of continuous ice cores dating back to 1.5 million years, uncovering climate dynamics across the Mid-Pleistocene Transition.',
            'body': 'After three seasons of round-the-clock drilling operations, the international field team at Little Dome C reached bedrock at a final depth of 3,115 meters. Preliminary dielectric profiling confirms that the basal ice layers preserve an uninterrupted atmospheric sequence extending back 1.5 million years.',
            'news_type': 'announcement',
            'source': 'Dome C Field Camp',
            'location': 'East Antarctic Plateau',
            'status': 'published',
            'published_at': '2026-03-24T08:00:00Z',
            'created_at': '2026-03-24T08:00:00Z'
        },
        {
            'title': 'Research Vessel Sir David Attenborough Departs Port Stanley for Bellingshausen Sea',
            'summary': 'The 60-day oceanographic cruise will deploy moored sediment traps and continuous plankton recorders across newly exposed coastal polynyas.',
            'body': 'Equipped with heavy seismic reflection systems and automated biological profilers, the expedition crew has embarked on its winter science leg to investigate rapid changes in benthic habitats following shelf iceberg detachment.',
            'news_type': 'expedition_dispatch',
            'source': 'Falkland Islands Logistics Depot',
            'location': 'Port Stanley / Bellingshausen Sea',
            'status': 'published',
            'published_at': '2026-04-02T14:00:00Z',
            'created_at': '2026-04-02T14:00:00Z'
        },
        {
            'title': 'Ny-Ålesund Atmospheric Observatory Records Earliest Spring Ozone Recovery',
            'summary': 'Balloon-borne ozonesonde profiles over Svalbard show stratospheric column recovery two weeks ahead of the 20-year climatological baseline.',
            'body': 'Continuous lidar and Dobson spectrophotometer measurements at Zeppelin Station indicate that early polar vortex breakup facilitated rapid mid-latitude air mass mixing across the European Arctic.',
            'news_type': 'research_update',
            'source': 'Zeppelin Atmospheric Observatory',
            'location': 'Ny-Ålesund, Svalbard',
            'status': 'published',
            'published_at': '2026-04-10T09:30:00Z',
            'created_at': '2026-04-10T09:30:00Z'
        },
        {
            'title': 'Autonomous Submersible Maps Previously Uncharted Sub-Ice Cavities Beneath Thwaites',
            'summary': 'Acoustic multibeam sonar surveys beneath the Eastern Ice Shelf reveal steep basal terrace formations accelerating warm-water intrusion.',
            'body': 'Deployed through a 600-meter hot-water borehole, the AUV completed 14 hours of autonomous navigation, capturing sub-meter bathymetry and high-frequency salinity gradients along the grounding zone.',
            'news_type': 'discovery',
            'source': 'International Thwaites Glacier Collaboration',
            'location': 'Amundsen Sea, West Antarctica',
            'status': 'published',
            'published_at': '2026-04-18T11:15:00Z',
            'created_at': '2026-04-18T11:15:00Z'
        },
        {
            'title': 'Arctic Science Ministerial Symposium 2026 Opens Call for Data Contributions',
            'summary': 'Polar data centers and early-career researchers are invited to submit interoperable cryosphere datasets and field protocols before June 15.',
            'body': 'This year’s symposium focuses on Pan-Arctic permafrost carbon accounting, community-led coastal observing networks, and open-access satellite altimetry harmonization.',
            'news_type': 'event',
            'source': 'Arctic Council Secretariat',
            'location': 'Tromsø, Norway / Virtual',
            'status': 'published',
            'published_at': '2026-04-25T16:00:00Z',
            'created_at': '2026-04-25T16:00:00Z'
        },
        {
            'title': 'MOSAiC Buoy Network Reports Thinning Multi-Year Ice Across Central Arctic Basin',
            'summary': 'Autonomous ice mass-balance buoys drifting toward Fram Strait indicate a 14% reduction in winter thermodynamic ice growth compared to 2020.',
            'body': 'Telemetry transmitted via Iridium satellites shows sustained ocean heat flux from the Atlantic water layer delaying basal freezing beneath second-year floes.',
            'news_type': 'research_update',
            'source': 'Central Arctic Buoy Array',
            'location': 'Fram Strait / 84°N',
            'status': 'published',
            'published_at': '2026-05-03T07:45:00Z',
            'created_at': '2026-05-03T07:45:00Z'
        },
        {
            'title': 'New Subglacial Lake Network Identified Under East Antarctic Dome A',
            'summary': 'Airborne ice-penetrating radar transects uncover 18 interconnected subglacial reservoirs cycling meltwater beneath 3.8 km of ice.',
            'body': 'Phase-sensitive radar interferometry detected seasonal surface elevation shifts of up to 1.2 meters, confirming active basal drainage events along the Gamburtsev Mountain flanks.',
            'news_type': 'discovery',
            'source': 'Polar Airborne Geophysics Consortium',
            'location': 'Dome A, East Antarctica',
            'status': 'published',
            'published_at': '2026-05-12T13:20:00Z',
            'created_at': '2026-05-12T13:20:00Z'
        },
        {
            'title': 'Summit Station Completes Winterover Resupply and Radiation Array Calibration',
            'summary': 'LC-130 ski-equipped aircraft delivered 12 metric tons of cryogenic instrumentation and solar-powered eddy-covariance towers to central Greenland.',
            'body': 'Technicians completed baseline calibration of the broadband pyrgeometer and snow-albedo sensors ahead of the peak melt-season observation window.',
            'news_type': 'expedition_dispatch',
            'source': 'Summit Camp Operations',
            'location': 'Greenland Ice Sheet (72°N)',
            'status': 'published',
            'published_at': '2026-05-19T18:10:00Z',
            'created_at': '2026-05-19T18:10:00Z'
        },
        {
            'title': 'CryoSat-2 and ICESat-2 Joint Calibration Workshop Scheduled for September',
            'summary': 'Cryosphere remote-sensing teams will convene in Hobart to align radar and laser freeboard retrievals for the 2026–2027 Austral Summer.',
            'body': 'Sessions will cover snow-depth uncertainty reduction, waveform retracking over rough deformed sea ice, and open-source Python processing pipelines.',
            'news_type': 'event',
            'source': 'Polar Remote Sensing Working Group',
            'location': 'Hobart, Tasmania',
            'status': 'published',
            'published_at': '2026-05-27T10:00:00Z',
            'created_at': '2026-05-27T10:00:00Z'
        },
        {
            'title': 'Open-Access Polar Telemetry API v2.4 Released for Partner Stations',
            'summary': 'Updated schema supports real-time permafrost borehole thermistors, AWS wind-gust streams, and automated DOI minting for field logs.',
            'body': 'Partner observatories in Svalbard, Toolik Lake, and McMurdo Sound can now stream standardized JSON-LD metadata directly into the PolarScope Knowledge Repository.',
            'news_type': 'announcement',
            'source': 'PolarScope Infrastructure Team',
            'location': 'Global Polar Network',
            'status': 'published',
            'published_at': '2026-06-04T12:00:00Z',
            'created_at': '2026-06-04T12:00:00Z'
        }
    ]

    for n in news_data:
        if NewsRepository.count({'title': n['title']}) == 0:
            NewsRepository.insert(n)
    print(f" Ensured news bulletins and field dispatches.")

    # 7. Audit log initial entry
    AuditLogRepository.log_action(
        str(admin_id),
        'system_seed',
        'database',
        details='Initial database seed completed with categories, articles, resources, and media.'
    )

    print("\nDatabase seeding completed successfully!")
    print("Admin credentials:")
    print(" Email:    admin@polarportal.org")
    print(" Password: adminpassword123\n")

if __name__ == '__main__':
    run_seed()
