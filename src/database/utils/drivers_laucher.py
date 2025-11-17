from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium import webdriver
import shutil


def initialize_chrome_driver(show_browser: bool = True) -> webdriver.Chrome:
    """
    Inicializa e configura o Chrome WebDriver com técnicas de "stealth" 
    para reduzir detecção de automação em sites. 
    Permite execução em modo visível (show_browser=True) ou em modo 
    headless (show_browser=False), mantendo comportamento consistente.
    
    Args:
        show_browser (bool, opcional): 
            Se True, abre o navegador visível em tela cheia.
            Se False, roda em modo headless.
            Default = True.

    Returns:
        webdriver.Chrome: Instância do Chrome WebDriver pronta para uso.
    """
    chrome_options = Options()
    if not show_browser:
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-popup-blocking")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"
    )

    driver_path = shutil.which("chromedriver") or "/usr/bin/chromedriver"
    service = Service(executable_path=driver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                window.navigator.chrome = { runtime: {} };
                Object.defineProperty(navigator, 'languages', {get: () => ['en-US','en']});
                Object.defineProperty(navigator, 'plugins', {get: () => [1,2,3,4,5]});
                """
            },
        )
    except Exception:
        pass

    if show_browser:
        try:
            driver.fullscreen_window()
        except Exception:
            pass

    return driver
