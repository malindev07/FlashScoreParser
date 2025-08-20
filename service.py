import csv
import time
from dataclasses import dataclass
from selenium.webdriver.common.by import By
from selenium.webdriver.ie.webdriver import WebDriver

from schema import TeamInfo, AvgTeamInfo


@dataclass
class FlashScoreService:
    driver: WebDriver
    urls_results: list[str]

    async def get_matches(self) -> dict[str, dict[str, str]]:
        matches_ret = {}
        # ПОиск последних 10 матчей команды
        for url in self.urls_results:
            print(f"Ищем матчи для {url}")
            self.driver.get(url=url)
            matches = self.driver.find_elements(By.CLASS_NAME, "event__match")

            for match in matches:
                home_team = match.find_element(
                    By.CLASS_NAME, "event__homeParticipant"
                ).text
                away_team = match.find_element(
                    By.CLASS_NAME, "event__awayParticipant"
                ).text
                match_id = match.get_attribute("id").split("_")[2]

                if home_team not in matches_ret:
                    matches_ret[home_team] = {match_id: "home"}
                else:
                    if len(matches_ret[home_team]) < 10:
                        matches_ret[home_team][match_id] = "home"

                if away_team not in matches_ret:
                    matches_ret[away_team] = {match_id: "away"}
                else:
                    if len(matches_ret[away_team]) < 10:
                        matches_ret[away_team][match_id] = "away"
                print(f"Найден матч {home_team} - {away_team}")
        return matches_ret

    async def get_team_info(self, matches: dict[str, dict[str, str]]) -> list[TeamInfo]:
        data = []
        try:
            # Предзагрузка всех страниц
            match_pages = {}
            for participant in matches:
                for match_id in matches[participant]:
                    if match_id not in match_pages:
                        # ищем данные по каждому матчу
                        print(
                            f"Ищем данные матча с id {match_id}, хозяева - {participant}"
                        )
                        self.driver.get(
                            f"https://www.flashscorekz.com/match/football/{match_id}/#/match-summary/match-statistics/0"
                        )
                        time.sleep(1)  # ждем для загрузки данных
                        match_pages[match_id] = self.driver.page_source

            # Обработка данных
            for participant in matches:
                team = TeamInfo()
                team.team = participant
                team.count_matches = len(matches[participant])
                team.count_another_team = team.count_matches

                for match_id in matches[participant]:
                    # Используем предзагруженную страницу
                    self.driver.execute_script(
                        "document.body.innerHTML = arguments[0];", match_pages[match_id]
                    )

                    # Поиск угловых
                    rows = self.driver.find_elements(
                        By.CLASS_NAME, "wcl-category_Ydwqh"
                    )
                    for row in rows:
                        try:
                            category = row.find_element(
                                By.CLASS_NAME, "wcl-category_6sT1J"
                            ).text
                            if category == "Угловые":
                                home_ugl = row.find_element(
                                    By.CLASS_NAME, "wcl-homeValue_3Q-7P"
                                ).text
                                away_ugl = row.find_element(
                                    By.CLASS_NAME, "wcl-awayValue_Y-QR1"
                                ).text

                                home_int = int(home_ugl)
                                away_int = int(away_ugl)
                                total_ugl = home_int + away_int

                                if matches[participant][match_id] == "home":
                                    team.sum_ind_ugl += home_int
                                    team.sum_another_team_ugl += away_int
                                else:
                                    team.sum_ind_ugl += away_int
                                    team.sum_another_team_ugl += home_int

                                team.sum_all_ugl += total_ugl
                                break  # выходим после нахождения угловых
                        except Exception as e:
                            continue
                    print(
                        f"Обработаны данные матча с id {match_id}, хозяева - {participant}"
                    )
                data.append(team)
            return data
        except Exception as e:
            raise e

        finally:
            self.driver.quit()

    async def get_avg_data(self, teams: list[TeamInfo]):
        data = []

        for team in teams:
            print(f"Считаем среднеие показатели для команды {team.team}")
            avg_team = AvgTeamInfo(
                team=team.team,
                avg_total=int(team.sum_all_ugl / team.count_matches),
                avg_ind_total=int(
                    team.sum_ind_ugl / team.count_matches,
                ),
                avg_sopernik_total=int(team.sum_another_team_ugl / team.count_matches),
            )
            data.append(avg_team)

        sorted_teams = sorted(data, key=lambda x: x.avg_total, reverse=True)
        return sorted_teams

    async def get_result(self) -> None:
        matches = await self.get_matches()
        team_info = await self.get_team_info(matches)
        avg_info = await self.get_avg_data(team_info)

        print(f"Записываем данные в CSV")
        with open("avg_ugl.csv", "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)

            # заголовки
            writer.writerow(
                [
                    "название команды",
                    "среднее значение тотала угловых",
                    "среднее значение индивидуального тотала угловых команды",
                    "среднее значение индивидуального тотала угловых команды соперников",
                ]
            )
            writer.writerow([""] * 5)

            # запись в csv
            for team in avg_info:
                writer.writerow(
                    [
                        team.team,
                        team.avg_total,
                        team.avg_ind_total,
                        team.avg_sopernik_total,
                    ]
                )
