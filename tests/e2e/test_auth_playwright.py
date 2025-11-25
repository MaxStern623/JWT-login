from playwright.sync_api import Page
import pytest


def register_page_flow(page: Page, base_url: str, user: dict):
    page.goto(f"{base_url}/register")
    page.fill('input#username', user['username'])
    page.fill('input#email', user['email'])
    page.fill('input#first_name', user['first_name'])
    page.fill('input#last_name', user['last_name'])
    page.fill('input#password', user['password'])
    page.fill('input#confirm_password', user['password'])
    page.click('button:has-text("Register")')


def login_page_flow(page: Page, base_url: str, username: str, password: str, remember: bool = False):
    page.goto(f"{base_url}/login")
    page.fill('input#username', username)
    page.fill('input#password', password)
    if remember:
        page.check('input#remember')
    page.click('button:has-text("Sign in")')


@pytest.mark.usefixtures("fastapi_server")
def test_register_success(page: Page, fastapi_server, fake_user_data):
    base_url = fastapi_server.rstrip('/')
    user = fake_user_data
    # Ensure password meets frontend criteria
    user['password'] = 'Aa1!secure'
    user['confirm_password'] = user['password']

    register_page_flow(page, base_url, user)

    # Wait for redirect to login or success message
    page.wait_for_timeout(1500)
    assert page.url.endswith('/login') or page.locator('#successAlert').is_visible(), "Registration did not succeed or redirect"


@pytest.mark.usefixtures("fastapi_server")
def test_login_success(page: Page, fastapi_server, fake_user_data):
    base_url = fastapi_server.rstrip('/')
    user = fake_user_data
    user['password'] = 'Aa1!secure'
    user['confirm_password'] = user['password']

    # Register user first via API to avoid timing issues
    page.request.post(f"{base_url}/auth/register", json=user)

    login_page_flow(page, base_url, user['username'], user['password'], remember=True)
    page.wait_for_timeout(1500)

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
    page.wait_for_timeout(500)

    # The frontend should show an error alert for weak password
    assert page.locator('#errorAlert').is_visible(), "Error alert not visible for short password"


@pytest.mark.usefixtures("fastapi_server")
def test_login_wrong_password_shows_error(page: Page, fastapi_server, fake_user_data):
    base_url = fastapi_server.rstrip('/')
    user = fake_user_data
    user['password'] = 'Aa1!secure'
    user['confirm_password'] = user['password']

    # Register user
    page.request.post(f"{base_url}/auth/register", json=user)

    # Attempt login with wrong password
    login_page_flow(page, base_url, user['username'], 'WrongPassword123')
    page.wait_for_timeout(500)

    assert page.locator('#errorAlert').is_visible(), "Error alert not visible for wrong login credentials"
