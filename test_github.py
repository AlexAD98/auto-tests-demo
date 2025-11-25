from playwright.sync_api import sync_playwright

def test_github_issues_search():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://github.com/microsoft/vscode/issues")
        page.wait_for_selector('input[name="query-builder-test"]')
        search_selector = 'input[name="query-builder-test"]'
        page.fill(search_selector, 'in:title bug')
        page.keyboard.press("Enter")
        page.wait_for_selector('div[aria-label="Issues"] div[role="rowheader"]')
        issue_titles = page.locator('div[aria-label="Issues"] div[role="rowheader"] a.Link--primary')
        titles_text = issue_titles.all_text_contents()
        for title in titles_text:
            print(f'Проверяем задачу: "{title}"')
            assert "bug" in title.lower(), f'В заголовке нет "bug": {title}'
        browser.close()

def test_github_issues_author_filter():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://github.com/microsoft/vscode/issues")
        page.wait_for_selector('summary[aria-label="Author"]')
        page.click('summary[aria-label="Author"]')
        page.wait_for_selector('input[aria-label="Filter users"]')
        page.fill('input[aria-label="Filter users"]', "bpasero")
        option_selector = 'label span[data-search-url*="bpasero"]'
        page.wait_for_selector(option_selector)
        page.click(option_selector)
        page.wait_for_selector('div[aria-label="Issues"] div[role="row"]')
        authors = page.locator('div[aria-label="Issues"] div[role="row"] div[role="gridcell"]:nth-child(3) a.Link--secondary')
        author_names = authors.all_text_contents()
        for author_name in author_names:
            print(f'Автор задачи: {author_name}')
            assert author_name.strip().lower() == "bpasero", f'Автор не bpasero: {author_name}'
        browser.close()

def test_github_advanced_search_stars_and_filename():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://github.com/search/advanced")
        page.select_option('select[name="l"]', 'Python')
        page.select_option('select[name="o"]', '>')
        page.fill('input[name="s"]', '20000')
        page.fill('input[name="fn"]', 'environment.yml')
        page.click('button[type="submit"]')
        page.wait_for_selector('ul.repo-list li')
        repos = page.locator('ul.repo-list li')
        count = repos.count()
        print(f'Найдено репозиториев: {count}')
        for i in range(count):
            repo_name = repos.nth(i).locator('a.v-align-middle').text_content().strip()
            print(f'\nРепозиторий: {repo_name}')
            stars_locator = repos.nth(i).locator('a.Link--muted[href$="/stargazers"]')
            stars_text = stars_locator.text_content().strip() if stars_locator.count() > 0 else "0"
            print(f'Звёзды (текст): {stars_text}')
            stars_number = parse_github_stars(stars_text)
            print(f'Звёзды (число): {stars_number}')
            assert stars_number > 20000, f'Репозиторий {repo_name} имеет {stars_number} звёзд, что <= 20000'
        browser.close()

def parse_github_stars(stars_text):
    stars_text = stars_text.lower().replace(",", "").strip()
    if 'k' in stars_text:
        return int(float(stars_text.replace('k', '')) * 1000)
    else:
        try:
            return int(stars_text)
        except ValueError:
            return 0

def test_skillbox_programming_courses_filter():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://skillbox.ru/code/")
        page.wait_for_selector('label:has-text("Профессия")')
        page.click('label:has-text("Профессия")')
        page.wait_for_selector('.rc-slider-handle')
        slider_handles = page.locator('.rc-slider-handle')
        slider_handles.nth(0).hover()
        page.mouse.down()
        page.mouse.move(100, 0, steps=10)
        page.mouse.up()
        slider_handles.nth(1).hover()
        page.mouse.down()
        page.mouse.move(-100, 0, steps=10)
        page.mouse.up()
        page.click('label:has-text("Python")')
        page.wait_for_selector('.catalog-card')
        courses = page.locator('.catalog-card')
        count = courses.count()
        print(f'Найдено курсов: {count}')
        assert count > 0, "Не найдено ни одного курса по фильтру!"
        browser.close()

def test_github_commit_activity_tooltip():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://github.com/microsoft/vscode/graphs/commit-activity")
        page.wait_for_selector('svg g')
        bars = page.locator('svg g rect')
        bars.nth(0).hover()
        tooltip = page.locator('.CommitActivityGraph-tooltip')
        tooltip.wait_for(state="visible")
        tooltip_text = tooltip.text_content()
        print(f'Tooltip text: {tooltip_text}')
        assert "commit" in tooltip_text.lower(), f'В tooltip нет слова "commit": {tooltip_text}'
        browser.close()