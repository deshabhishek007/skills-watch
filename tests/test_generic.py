"""Generic collector: a bot challenge is a failure, an empty careers page is not."""

import pytest

from skills_watch.collectors.base import FetchError
from skills_watch.collectors.generic import GenericCollector
from skills_watch.models import CompanyConfig


class FakeClient:
    def __init__(self, page):
        self.page = page

    def get(self, url, headers=None):
        return self.page


def collect(page):
    company = CompanyConfig(company="Acme", careers_url="https://acme.test/careers/")
    return GenericCollector(FakeClient(page)).collect(company)


@pytest.mark.parametrize("page", [
    "<html><head><title>Bot Verification</title></head></html>",
    '<form id="lsrecaptcha-form" action="/.lsrecap/recaptcha?"></form>',
    "<title>Just a moment...</title>",
])
def test_bot_challenge_is_a_failure(page):
    with pytest.raises(FetchError, match="bot-verification page"):
        collect(page)


def test_empty_page_with_captcha_form_is_not_a_failure():
    page = ('<title>Careers</title><p>No available positions.</p>'
            '<div class="g-recaptcha"></div>')
    assert collect(page) == []
