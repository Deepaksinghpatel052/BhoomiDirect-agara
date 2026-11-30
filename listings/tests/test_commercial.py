from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from listings.models import Listing
from locations.models import Locality, Tehsil


class CommercialSectionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        tehsil = Tehsil.objects.create(name="Agra Sadar")
        loc = Locality.objects.create(name="Kamla Nagar", tehsil=tehsil, latitude=27.21, longitude=78.02)

        def make(title, ptype):
            return Listing.objects.create(
                title=title, description="x", price=Decimal("1000000"), area_value=Decimal("100"),
                property_type=ptype, locality=loc,
            )

        cls.plot = make("Residential plot Kamla Nagar", "residential_plot")
        cls.shop = make("Ground floor shop Kamla Nagar", "shop")
        cls.building = make("G+4 commercial building", "commercial_building")

    def test_commercial_url_shows_only_commercial(self):
        res = self.client.get(reverse("listings:commercial_list"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, self.shop.title)
        self.assertContains(res, self.building.title)
        self.assertNotContains(res, self.plot.title)

    def test_buy_url_excludes_commercial(self):
        res = self.client.get(reverse("listings:list"))
        self.assertContains(res, self.plot.title)
        self.assertNotContains(res, self.shop.title)

    def test_commercial_filter_offers_only_commercial_types(self):
        res = self.client.get(reverse("listings:commercial_list"))
        choices = [v for v, _ in res.context["form"].fields["property_type"].choices]
        self.assertIn("shop", choices)
        self.assertNotIn("residential_plot", choices)

    def test_commercial_listing_url_and_redirect(self):
        url = self.shop.get_absolute_url()
        self.assertTrue(url.startswith("/commercial-property-in-agra/"))
        self.assertEqual(self.client.get(url).status_code, 200)
        old = reverse("listings:detail", args=[self.shop.slug])
        self.assertRedirects(self.client.get(old), url, status_code=301)

    def test_commercial_inquiry(self):
        res = self.client.post(self.shop.inquiry_url, {"name": "Ravi", "phone": "9876543210"})
        self.assertRedirects(res, self.shop.get_absolute_url())
        self.assertEqual(self.shop.inquiries.count(), 1)
