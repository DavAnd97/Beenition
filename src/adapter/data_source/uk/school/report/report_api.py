# ruff : noqa: C901, PLR0912
import http

from bs4 import BeautifulSoup

from src.adapter.data_source.data_source import HttpFileDataSource
from src.adapter.protocol.http import PHttpClient
from src.common.time import nta_strptime_to_dt_utc
from src.domain.types import URL
from src.usecase.protocol.get_school_report import PGetSchoolReport, Report


class ReportAPI(PGetSchoolReport):
    def __init__(self, http_provider: PHttpClient) -> None:
        self._http_provider = http_provider

    def get_reports(self, school_registration_number: str) -> list[Report] | None:
        schools_response = self._http_provider.get(
            URL(f"https://reports.ofsted.gov.uk/search?q={school_registration_number}")
        )
        if schools_response.status_code == http.HTTPStatus.NOT_FOUND:
            # We could not find any reports for this school
            return None
        schools_response.raise_for_status()
        school_bs4 = BeautifulSoup(schools_response.body, "html.parser")
        schools = school_bs4.select(
            "#main > div.container > div:nth-child(2) >"
            " div.col.two-thirds-sm.main-column.search-results"
        )
        link_to_school = None
        for school in schools:
            selected_urn = school.select_one("ul > li > ul:nth-child(5) > li:nth-child(2)")
            if selected_urn is None:
                continue
            urn = selected_urn.text.split(":")[1].strip()
            if urn == school_registration_number:
                selected_a_href = school.select_one("ul > li > h3 > a")
                if selected_a_href is None:
                    continue
                link_to_school = f"https://reports.ofsted.gov.uk" f"{selected_a_href.get('href')}"
                break

        if link_to_school is None:
            return None

        school_report_response = self._http_provider.get(URL(link_to_school))
        school_report_response.raise_for_status()

        reports = []

        school_report_bs4 = BeautifulSoup(school_report_response.body, "html.parser")
        timeline = school_report_bs4.find_all("li", class_="timeline__day")
        for report in timeline:
            # In format 23 March 2021
            selected_report_date = report.select_one("div > p > time")
            if selected_report_date is None:
                continue
            report_date = nta_strptime_to_dt_utc(selected_report_date.text, "%d %B %Y")
            # report heading
            selected_report_heading = report.select_one("div > span > a")
            if selected_report_heading is None:
                continue
            report_heading = selected_report_heading.text
            if "inspection".lower() in report_heading.lower():
                report_type = "School Inspection"
                selected_rating = selected_report_heading.select_one("strong")
                rating = selected_rating.text if selected_rating is not None else None
            else:
                deeper_selected_report_heading = selected_report_heading.select_one("strong")
                if deeper_selected_report_heading is not None:
                    report_type = deeper_selected_report_heading.text.strip()
                else:
                    report_type = report_heading.strip()
                rating = None

            # report link
            selected_report_link = report.select_one("div > span > a")
            if selected_report_link is None:
                continue
            report_link = selected_report_link.get("href")
            if isinstance(report_link, list) or report_link is None:
                continue

            reports.append(
                Report(
                    report_type=report_type,
                    status=rating,
                    report_date=report_date,
                    link=URL(report_link),
                    get_datasource=lambda report_link=report_link: HttpFileDataSource(
                        http_provider=self._http_provider, remote_path=URL(report_link)
                    ),
                )
            )
        return reports
