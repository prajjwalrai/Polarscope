from django.urls import path
from django.views.generic.base import RedirectView
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    # Direct friendly topic redirects
    path('arctic-research/', RedirectView.as_view(url='/explore/arctic-research/', permanent=False), name='arctic_research_redirect'),
    path('antarctic-research/', RedirectView.as_view(url='/explore/antarctic-research/', permanent=False), name='antarctic_research_redirect'),
    path('climate-science/', RedirectView.as_view(url='/explore/climate-science/', permanent=False), name='climate_science_redirect'),
    path('glaciology/', RedirectView.as_view(url='/explore/glaciology/', permanent=False), name='glaciology_redirect'),
    path('polar-oceans/', RedirectView.as_view(url='/explore/polar-oceans/', permanent=False), name='polar_oceans_redirect'),
    path('polar-wildlife/', RedirectView.as_view(url='/explore/polar-wildlife/', permanent=False), name='polar_wildlife_redirect'),
    path('atmospheric-science/', RedirectView.as_view(url='/explore/atmospheric-science/', permanent=False), name='atmospheric_science_redirect'),
    path('scientific-expeditions/', RedirectView.as_view(url='/explore/scientific-expeditions/', permanent=False), name='scientific_expeditions_redirect'),
]
