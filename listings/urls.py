from django.urls import path

from . import views

app_name = "listings"

urlpatterns = [
    path("buy-property-in-agra/", views.listing_list, name="list"),
    path("buy-property-in-agra/<slug:slug>/", views.listing_detail, name="detail"),
    path("buy-property-in-agra/<slug:slug>/inquiry/", views.listing_inquiry, name="inquiry"),
    # Separate commercial section: only shops, offices, showrooms, warehouses,
    # multi-storey buildings and commercial / industrial land.
    path("commercial-property-in-agra/", views.listing_list, {"commercial": True}, name="commercial_list"),
    path("commercial-property-in-agra/<slug:slug>/", views.listing_detail, {"commercial": True}, name="commercial_detail"),
    path(
        "commercial-property-in-agra/<slug:slug>/inquiry/",
        views.listing_inquiry,
        {"commercial": True},
        name="commercial_inquiry",
    ),
]
