from playwright.sync_api import expect

from pharmaphriend.model_adapter import FAKE_REPLY


def test_chat_shows_fake_reply_and_token_usage(page, base_url):
    """Given the chat page, when a message is sent, the fake reply and usage appear."""
    page.goto(base_url)
    page.locator("#message-input").fill("What are statins?")
    page.locator("#chat-form button[type='submit']").click()

    expect(page.get_by_text(FAKE_REPLY, exact=True)).to_be_visible()
    page.get_by_text("See message information", exact=True).click()
    expect(page.get_by_text("Usage: 123 input · 45 output tokens", exact=True)).to_be_visible()
