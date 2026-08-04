from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

import pandas as pd
import time
import re
import os


# ==========================================
# SETUP CHROME
# ==========================================

def setup_driver():

    options = Options()
    options.add_argument("--start-maximized")

    service = Service(
        ChromeDriverManager().install()
    )

    driver = webdriver.Chrome(
        service=service,
        options=options
    )

    return driver


# ==========================================
# SCRAPE IMDb TOP 250
# ==========================================

def scrape_imdb():

    driver = setup_driver()

    url = "https://www.imdb.com/chart/top/"

    print("Opening IMDb Top 250...")

    driver.get(url)

    time.sleep(5)

    print("Page title:", driver.title)

    # ==========================================
    # HUMAN VERIFICATION
    # ==========================================

    if "Human Verification" in driver.title:

        print()
        print("==============================================")
        print("IMDb HUMAN VERIFICATION DETECTED")
        print("==============================================")
        print()
        print("Complete the verification in Chrome.")
        print("Wait until the IMDb Top 250 page appears.")
        print()
        print("Then return to PowerShell.")
        print()

        input(
            "Press ENTER after verification is complete..."
        )

        time.sleep(5)

    # ==========================================
    # FIND MOVIES
    # ==========================================

    movies = driver.find_elements(
        By.CSS_SELECTOR,
        "li.ipc-metadata-list-summary-item"
    )

    print()
    print("Movies found:", len(movies))

    if len(movies) == 0:

        print("ERROR: No movies found.")

        driver.quit()

        return []

    data = []

    # ==========================================
    # SCRAPE EACH MOVIE
    # ==========================================

    for i, movie in enumerate(
        movies[:250],
        start=1
    ):

        try:

            # ----------------------------------
            # GET VISIBLE TEXT
            # ----------------------------------

            text = movie.text.strip()

            lines = [
                line.strip()
                for line in text.split("\n")
                if line.strip()
            ]

            # ----------------------------------
            # TITLE
            # ----------------------------------

            title = "N/A"

            for line in lines:

                if re.match(
                    r"^\d+\.",
                    line
                ):
                    continue

                if line.startswith("#"):
                    continue

                if re.fullmatch(
                    r"(19|20)\d{2}",
                    line
                ):
                    continue

                if re.fullmatch(
                    r"\d\.\d",
                    line
                ):
                    continue

                if "rating" in line.lower():
                    continue

                title = line

                break

            # ----------------------------------
            # YEAR
            # ----------------------------------

            year = "N/A"

            # METHOD 1:
            # Search the complete HTML

            html = movie.get_attribute(
                "outerHTML"
            )

            year_matches = re.findall(
                r"\b(?:19|20)\d{2}\b",
                html
            )

            if year_matches:

                year = year_matches[0]

            # METHOD 2:
            # Search visible text

            if year == "N/A":

                year_match = re.search(
                    r"\b(?:19|20)\d{2}\b",
                    text
                )

                if year_match:

                    year = year_match.group()

            # METHOD 3:
            # Search metadata elements

            if year == "N/A":

                elements = movie.find_elements(
                    By.CSS_SELECTOR,
                    "*"
                )

                for element in elements:

                    try:

                        value = (
                            element.text.strip()
                        )

                        if re.fullmatch(
                            r"(19|20)\d{2}",
                            value
                        ):

                            year = value

                            break

                    except:
                        pass

            # ----------------------------------
            # RATING
            # ----------------------------------

            rating = "N/A"

            rating_selectors = [

                "span.ipc-rating-star--rating",

                ".ipc-rating-star--rating",

                "span.ipc-rating-star"

            ]

            for selector in rating_selectors:

                try:

                    element = movie.find_element(
                        By.CSS_SELECTOR,
                        selector
                    )

                    rating_text = (
                        element.text.strip()
                    )

                    rating_match = re.search(
                        r"\d\.\d",
                        rating_text
                    )

                    if rating_match:

                        rating = (
                            rating_match.group()
                        )

                        break

                except:

                    pass

            # ----------------------------------
            # STORE DATA
            # ----------------------------------

            data.append({

                "Rank": i,

                "Title": title,

                "Year": year,

                "Rating": rating

            })

            print(
                f"{i}. {title} | "
                f"Year: {year} | "
                f"Rating: {rating}"
            )

        except Exception as e:

            print(
                f"Error processing movie {i}: {e}"
            )

    driver.quit()

    return data


# ==========================================
# SAVE CSV
# ==========================================

def save_csv(data):

    filename = "imdb_top_250.csv"

    df = pd.DataFrame(
        data,
        columns=[
            "Rank",
            "Title",
            "Year",
            "Rating"
        ]
    )

    df.to_csv(
        filename,
        index=False,
        encoding="utf-8-sig"
    )

    full_path = os.path.abspath(
        filename
    )

    print()
    print("==============================================")
    print("CSV FILE CREATED")
    print("==============================================")

    print(
        "Movies saved:",
        len(df)
    )

    print()
    print(
        "File saved at:",
        full_path
    )

    print("==============================================")

    print()
    print("First 5 movies:")

    print(
        df.head().to_string(
            index=False
        )
    )


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print()
    print("==============================================")
    print("IMDb MOVIE RATING SCRAPER")
    print("==============================================")
    print()

    movies = scrape_imdb()

    save_csv(movies)

    print()
    print("Done!")
