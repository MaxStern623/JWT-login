from playwright.sync_api import Page, expect
import pytest


def register_page_flow(page: Page, base_url: str, user: dict):
    page.goto(f"{base_url}/register")
    # Use data-testid attributes added to the template for robustness
    page.fill('input[data-testid="register-username"]', user['username'])
    page.fill('input[data-testid="register-email"]', user['email'])
    page.fill('input[data-testid="register-first-name"]', user['first_name'])
    page.fill('input[data-testid="register-last-name"]', user['last_name'])
    page.fill('input[data-testid="register-password"]', user['password'])
    page.fill('input[data-testid="register-confirm-password"]', user['password'])
    # Click and wait for network activity to settle
    with page.expect_navigation(wait_until="networkidle", timeout=5000):
        page.click('button[data-testid="register-submit"]')


def login_page_flow(page: Page, base_url: str, username: str, password: str, remember: bool = False):
    page.goto(f"{base_url}/login")
    page.fill('input[data-testid="login-username"]', username)
    page.fill('input[data-testid="login-password"]', password)
    if remember:
        page.check('input[data-testid="login-remember"]')
    # Click and wait for network activity to settle
    with page.expect_navigation(wait_until="networkidle", timeout=5000):
        page.click('button[data-testid="login-submit"]')


@pytest.mark.usefixtures("fastapi_server")
def test_register_success(page: Page, fastapi_server, fake_user_data):
    base_url = fastapi_server.rstrip('/')
    user = fake_user_data
    # Ensure password meets frontend criteria
    user['password'] = 'Aa1!secure'
    user['confirm_password'] = user['password']

    register_page_flow(page, base_url, user)

    # Wait for either redirect to /login or success alert visibility
    # Either we get redirected to /login or a success alert appears
    try:
        expect(page).to_have_url(lambda url: url.endswith('/login'), timeout=5000)
    except AssertionError:
        expect(page.locator('div[data-testid="register-success"]')).to_be_visible(timeout=5000)


@pytest.mark.usefixtures("fastapi_server")
def test_login_success(page: Page, fastapi_server, fake_user_data):
    base_url = fastapi_server.rstrip('/')
    user = fake_user_data
    user['password'] = 'Aa1!secure'
    user['confirm_password'] = user['password']

    # Register user first via API to avoid timing issues
    reg_resp = page.request.post(f"{base_url}/auth/register", json=user)
    assert reg_resp.status == 201, f"Pre-registration failed: {reg_resp.status} {reg_resp.text()[:200]}"

    login_page_flow(page, base_url, user['username'], user['password'], remember=True)

    # Wait for successful redirect to dashboard or success alert
    try:
        expect(page).to_have_url(lambda url: url.endswith('/dashboard'), timeout=5000)
    except AssertionError:
        expect(page.locator('div[data-testid="login-success"]')).to_be_visible(timeout=5000)

    # Verify tokens stored in localStorage
    access = page.evaluate("() => window.localStorage.getItem('access_token')")
    refresh = page.evaluate("() => window.localStorage.getItem('refresh_token')")
    assert access is not None and refresh is not None, "Tokens were not stored after login"


@pytest.mark.usefixtures("fastapi_server")
def test_register_short_password_shows_error(page: Page, fastapi_server, fake_user_data):
    base_url = fastapi_server.rstrip('/')
    user = fake_user_data
    user['password'] = 'short'
    user['confirm_password'] = user['password']

    register_page_flow(page, base_url, user)

    # Error alert should become visible
    expect(page.locator('div[data-testid="register-error"]')).to_be_visible(timeout=2000)


@pytest.mark.usefixtures("fastapi_server")
def test_login_wrong_password_shows_error(page: Page, fastapi_server, fake_user_data):
    base_url = fastapi_server.rstrip('/')
    user = fake_user_data
    user['password'] = 'Aa1!secure'
    user['confirm_password'] = user['password']

    # Register user
    reg_resp = page.request.post(f"{base_url}/auth/register", json=user)
    assert reg_resp.status == 201, "Pre-registration failed"

    # Attempt login with wrong password
    login_page_flow(page, base_url, user['username'], 'WrongPassword123')

    # Error alert should appear
    expect(page.locator('div[data-testid="login-error"]')).to_be_visible(timeout=2000)
