import asyncio
import time

from selenium import webdriver

from service import FlashScoreService

eng_url = "https://www.flashscorekz.com/football/england/premier-league-2024-2025/standings/#/lAkHuyP3/table/overall"
eng_results = (
    "https://www.flashscorekz.com/football/england/premier-league-2024-2025/results/"
)
spain_url = "https://www.flashscorekz.com/football/spain/laliga-2024-2025/#/dINOZk9Q/table/overall"
spain_results = "https://www.flashscorekz.com/football/spain/laliga-2024-2025/results/"
li_urls_overall = [eng_url, spain_url]
li_urls_results = [eng_results, spain_results]


async def main():
    driver = webdriver.Remote(
        command_executor="http://localhost:4444/wd/hub",
        options=webdriver.ChromeOptions(),
    )
    service = FlashScoreService(driver=driver, urls_results=li_urls_results)

    start_time = time.time()
    await service.get_result()
    end_time = time.time()
    print(f"Время выполнения {end_time-start_time}")


if __name__ == "__main__":
    asyncio.run(main())
