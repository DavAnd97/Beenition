# ruff: noqa: ERA001
import pathlib
import re
import threading
import typing as t
import uuid
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import playwright.sync_api
import pyvips
from loguru import logger
from PIL import Image
from playwright.sync_api import Playwright, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from src.adapter.protocol.http import PHttpClient
from src.domain.house import (
    Agent,
    AgentId,
    Currency,
    HoldType,
    PaymentDuration,
    TransactionType,
)
from src.domain.location import Address, Country, Location
from src.domain.types import URL
from src.usecase.protocol.etl.extract_llm import PExtractLLM
from src.usecase.protocol.etl.scraped_house import (
    PGetScrapedHouse,
    ScrapedHouse,
)
from src.usecase.protocol.geocode import PGeocode

# Constants for URLs and timeouts
RENT_URL: str = "https://www.benhams.com/property-to-rent/?search%5B%5D=&min=&max="
PURCHASE_URL: str = "https://www.benhams.com/property-for-sale/?search%5B%5D=&min=&max="
PAGE_LOAD_TIMEOUT: int = 60_000
SCROLL_WAIT_TIME: int = 10_000
LOAD_MORE_WAIT_TIME: int = 10_000


class Benhams(PGetScrapedHouse):
    def __init__(
        self,
        http_client: PHttpClient,
        extract_llm: PExtractLLM,
        path: pathlib.Path,
        gecoder: PGeocode,
    ) -> None:
        self.http_client = http_client
        self.extract_llm = extract_llm
        self.path = path
        self.gecoder = gecoder

    def _extract_address(self, text: str) -> Address:
        try:
            road_name, locality, postcode = text.split(",")
            return Address(
                house_number=None,
                street=road_name,
                county=None,
                locality=locality,
                town_city=None,
                district=None,
                postcode=postcode,
                country=Country.GB,
            )
        except ValueError:
            return Address(
                house_number=None,
                street=None,
                county=None,
                locality=None,
                town_city=None,
                district=None,
                postcode=None,
                country=Country.GB,
            )

    def _download_image(
        self, src_path: URL, image_folder: pathlib.Path, file_name: str
    ) -> pathlib.Path:
        photo_name = file_name.split("?")[0] if "?" in file_name else file_name
        photo_path = self.http_client.download_file(src_path, image_folder / photo_name)
        if photo_path.suffix == ".webp":
            im = Image.open(photo_path)
            im = im.convert("RGB")
            photo_path = image_folder / f"{photo_path.stem}.jpg"
            im.save(photo_path)
        return photo_path

    def _download_images(self, photos: list, image_folder: pathlib.Path) -> list[pathlib.Path]:
        scraped_photos_paths = []
        scraped_photos_paths_urls = set()
        lock = threading.Lock()

        def process_photo(src_path: URL | None, lock: threading.Lock) -> pathlib.Path | None:
            with lock:
                if not src_path or src_path in scraped_photos_paths_urls:
                    return None
                scraped_photos_paths_urls.add(src_path)

            photo_name = f"{uuid.uuid4()}-{src_path.split("/")[-1]}"
            photo_path = self._download_image(src_path, image_folder, photo_name)

            with lock:  # Ensure thread-safe access to the shared list
                scraped_photos_paths.append(photo_path)

            return photo_path

        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(process_photo, URL(photo.get_attribute("src")), lock)
                for photo in photos
            ]
            for future in futures:
                future.result()
        return scraped_photos_paths

    def _download_floor_plan(
        self, property_page: playwright.sync_api.Page, image_folder: pathlib.Path
    ) -> pathlib.Path | None:
        if property_page.locator("#draggable-floorplan img").count():
            src_path_raw = property_page.locator("#draggable-floorplan img").first.get_attribute(
                "src"
            )

            if src_path_raw:
                src_path = URL(src_path_raw)
                floor_plan_name = src_path.split("/")[-1]
                return self._download_image(src_path, image_folder, floor_plan_name)
        return None

    def _download_epc_rating_image(
        self, property_page: playwright.sync_api.Page, image_folder: pathlib.Path
    ) -> pathlib.Path | None:
        try:
            if property_page.locator("#epc_tab img").count():
                src_path_raw = property_page.locator("#epc_tab img").first.get_attribute("src")
                if src_path_raw:
                    src_path = URL(src_path_raw)
                    epc_name = src_path.split("/")[-1]
                    return self._download_image(src_path, image_folder, epc_name)
        except Exception as e:
            logger.debug(f"Error downloading EPC rating image: {e}")
        return None

    def _clean_numeric_value(self, value: str) -> str:
        return re.sub(r"[^\d.]", "", value)

    def _get_text_attribute(
        self,
        element: playwright.sync_api.Locator,
        attribute: re.Pattern[str],
        default_str: None | str = None,
    ) -> str | None:
        if element.filter(has_text=attribute).count():
            return element.get_by_text(attribute).inner_text()
        return default_str

    def _get_logo(self, image_folder: pathlib.Path) -> pathlib.Path:
        logo_path = image_folder / "logo.png"
        tmp_logo_path = self.http_client.download_file(
            URL("https://media.benhams.com/production/frontend/img/logo.svg"),
            image_folder / "logo.svg",
        )
        logo_svg: pyvips.Image = pyvips.Image.new_from_file(str(tmp_logo_path.absolute()))  # type: ignore

        # Convert the SVG to PNG
        logo_svg.write_to_file(vips_filename=str(logo_path.absolute()))
        return logo_path

    @staticmethod
    def _route_intercept(request: playwright.sync_api.Route) -> None:
        if "https://www.benhams.com/api" in request.request.url:
            logger.debug(f"Getting: {request.request.url}")
            # Manually fetch the data
            response = request.fetch(
                url=request.request.url,
                method=request.request.method,
                headers=request.request.headers,
                max_retries=15,
                timeout=30_000,
            )
            logger.debug(f"Response: {response.status}")
            request.fulfill(
                status=response.status,
                headers=response.headers,
                body=response.body(),
            )

        elif "benhams" in request.request.url and request.request.resource_type != "image":
            logger.debug(f"Getting: {request.request.url}")
            request.continue_()
        else:
            request.abort()

    def _scrape_property_listings(  # noqa: PLR0915,C901,PLR0912
        self,
        playwright: Playwright,
        image_folder: pathlib.Path,
        url: str,
        transaction_type: TransactionType,
        payment_duration: PaymentDuration,
        logo_path: pathlib.Path,
    ) -> dict[tuple[Agent, pathlib.Path], t.Iterator[ScrapedHouse]]:
        browser = playwright.chromium.launch(headless=True, args=[])
        context = browser.new_context()
        page = context.new_page()
        page.route("**", self._route_intercept)
        page.goto(url, timeout=PAGE_LOAD_TIMEOUT)

        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        for _ in range(30):
            if page.get_by_role("link", name="Load more").is_visible():
                logger.debug("Loading more properties")
                break

        while (
            page.get_by_role("link", name="Load more").is_visible()
            or page.get_by_role("link", name="Loading...").is_visible()
        ):
            if page.get_by_role("link", name="Load more").is_visible():
                try:
                    logger.debug("Clicking load more")
                    page.get_by_role("link", name="Load more").click(
                        timeout=LOAD_MORE_WAIT_TIME, no_wait_after=True
                    )
                except PlaywrightTimeoutError:
                    logger.debug("Timeout error. Retrying.")

            if page.get_by_role("link", name="Loading...").is_visible():
                logger.debug("Loading")

            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(SCROLL_WAIT_TIME)

        page.wait_for_timeout(SCROLL_WAIT_TIME)
        property_listings = page.locator(".property-listing-discrpition").all()
        scraped_houses_agent: dict[tuple[Agent, pathlib.Path], list[ScrapedHouse]] = defaultdict(
            list
        )

        for property_listing in property_listings:
            property_page = None
            try:
                scraped_price: str = property_listing.locator(
                    ".pcm-price" if transaction_type == TransactionType.RENT else ".price"
                ).inner_text()
                scraped_link: str | None = (
                    property_listing.locator("a").all()[0].get_attribute("href")
                )
                if not scraped_link:
                    logger.debug("No link found for property. Skipping property.")
                    continue
                logger.debug(f"Scrapping: {scraped_link}")
                scraped_address: str = property_listing.locator("a").all()[0].inner_text()
                scraped_bathrooms: str = (
                    self._get_text_attribute(
                        property_listing, re.compile(r"bathroom", re.IGNORECASE), default_str="0"
                    )
                    or "0"
                )
                scraped_bedrooms: str = (
                    self._get_text_attribute(
                        property_listing, re.compile(r"bedroom", re.IGNORECASE)
                    )
                    or self._get_text_attribute(
                        property_listing, re.compile(r"studio", re.IGNORECASE), default_str="0"
                    )
                    or "0"
                )

                leasehold: bool = (
                    property_listing.filter(
                        has_text=re.compile(r"leasehold", re.IGNORECASE)
                    ).count()
                    > 0
                )

                freehold: bool = (
                    property_listing.filter(has_text=re.compile(r"freehold", re.IGNORECASE)).count()
                    > 0
                )

                if leasehold and freehold:
                    logger.warning("Property is both leasehold and freehold.")
                    raise RuntimeError("Property is both leasehold and freehold.")  # noqa: TRY301
                if leasehold:
                    hold_type = HoldType.LEASEHOLD
                elif freehold:
                    hold_type = HoldType.FREEHOLD
                else:
                    hold_type = HoldType.UNKNOWN

                scraped_branch: str = (
                    property_listing.locator(".branch-contact-num")
                    .first.inner_text()
                    .replace(
                        property_listing.locator(".branch-contact-num")
                        .first.locator("strong")
                        .inner_text(),
                        "",
                    )
                )
                scraped_telephone: str = property_listing.locator(
                    "a", has_text=re.compile(r"\b(?: ?\d)+\b")
                ).first.inner_text()

                property_page = context.new_page()
                property_page.goto(scraped_link, timeout=PAGE_LOAD_TIMEOUT)
                photos = property_page.locator(".carousel-inner img").all()
                scraped_photos_paths = self._download_images(photos, image_folder)
                floor_plan_path = self._download_floor_plan(property_page, image_folder)

                epc_rating_path = self._download_epc_rating_image(property_page, image_folder)
                description = property_page.locator(
                    "#scrollSectionSale"
                    if payment_duration == PaymentDuration.ONE_OFF
                    else "#scrollSectionRent"
                ).inner_text()
                list(set(property_page.locator(".features-listing li").all_text_contents()))

                scraped_price = self._clean_numeric_value(scraped_price)
                scraped_bedrooms: str = (
                    "1"
                    if "Studio" in scraped_bedrooms
                    else self._clean_numeric_value(scraped_bedrooms)
                )
                scraped_bathrooms: str = self._clean_numeric_value(scraped_bathrooms)
                price = float(scraped_price)

                location: Location | None = self.gecoder.get_location(scraped_address)

                if location is None:
                    logger.debug(
                        f"Location not found for address: {scraped_address} Skipping property."
                    )
                    continue

                scraped_house = ScrapedHouse(
                    price=price,
                    address=self._extract_address(scraped_address),
                    epc_rating_image=epc_rating_path,
                    floor_plan_image=floor_plan_path,
                    price_tbd=False,
                    images=scraped_photos_paths,
                    epc_rating=None,
                    bedrooms=int(scraped_bedrooms),
                    bathrooms=int(scraped_bathrooms),
                    description=description,
                    metadata={},
                    transaction_type=transaction_type,
                    payment_currency=Currency.GBP,
                    payment_duration=payment_duration,
                    location=location,
                    hold_type=hold_type,
                    site_url=scraped_link,
                )

                branch_name = "Benhams " + scraped_branch.strip()

                agent = Agent(
                    id=AgentId.build(branch_name),
                    name=branch_name,
                    phone_contact=scraped_telephone,
                    address=None,
                    logo=None,
                )

                scraped_houses_agent[agent, logo_path].append(scraped_house)

            except Exception as e:
                logger.debug(f"Error processing property: {e}.")
            finally:
                if property_page and not property_page.is_closed():
                    property_page.close()

        context.close()
        browser.close()

        return scraped_houses_agent  # type: ignore

    def download_rent_house(
        self, playwright: Playwright, image_folder: pathlib.Path, logo_path: pathlib.Path
    ) -> dict[tuple[Agent, pathlib.Path], t.Iterator[ScrapedHouse]]:
        return self._scrape_property_listings(
            playwright,
            image_folder,
            RENT_URL,
            TransactionType.RENT,
            PaymentDuration.MONTHLY,
            logo_path,
        )

    def download_purchase_house(
        self, playwright: Playwright, image_folder: pathlib.Path, logo_path: pathlib.Path
    ) -> dict[tuple[Agent, pathlib.Path], t.Iterator[ScrapedHouse]]:
        return self._scrape_property_listings(
            playwright,
            image_folder,
            PURCHASE_URL,
            TransactionType.SALE,
            PaymentDuration.ONE_OFF,
            logo_path,
        )

    def get_scraped_house(self) -> dict[tuple[Agent, pathlib.Path], t.Iterator[ScrapedHouse]]:
        logo_path = self._get_logo(self.path)
        with sync_playwright() as p:
            purchase = self.download_purchase_house(p, self.path, logo_path)
        with sync_playwright() as p:
            rental = self.download_rent_house(p, self.path, logo_path)

        all_houses = defaultdict(list)
        agent_path: tuple[Agent, pathlib.Path]
        houses: t.Iterator[ScrapedHouse]
        for agent_path, houses in rental.items():
            all_houses[agent_path].extend(houses)
        for agent_path, houses in purchase.items():
            all_houses[agent_path].extend(houses)

        return all_houses  # type: ignore
