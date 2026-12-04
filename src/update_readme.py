import requests
import asciichartpy as ac
from datetime import date

USERNAME = "ptitewaguri"
HEADERS = {
    "User-Agent": "readme-chart-bot/1.0"  # a fake browser UA gets Cloudflare-blocked (403)
}
GAME_COUNT = 100


def get_json(url):
    r = requests.get(url, headers=HEADERS)
    r.raise_for_status()
    return r.json()


def fetch_ratings():
    url = f"https://api.chess.com/pub/player/{USERNAME}/games/archives"
    archives = get_json(url)["archives"][::-1]

    ratings = []
    for archive_url in archives:
        if len(ratings) >= GAME_COUNT:
            break
        games = get_json(archive_url).get("games", [])
        for game in reversed(games):
            if len(ratings) >= GAME_COUNT:
                break
            if game.get("time_class") != "rapid" or game.get("rules") != "chess":
                continue
            color = "white" if game["white"]["username"].lower() == USERNAME.lower() else "black"
            ratings.append(game[color]["rating"])

    return list(reversed(ratings))


def main():
    ratings = fetch_ratings()
    if not ratings:
        print("No rapid games found.")
        return

    chart = ac.plot(ratings, {"height": 17, "min": min(ratings), "max": max(ratings)})
    chart_block = f"{chart}\n\n  Chart last updated - {date.today()}"

    with open("README.tpl") as f:
        readme = f.read()

    readme = readme.replace("{{ RATINGS_PLACEHOLDER }}", chart_block)

    with open("README.md", "w") as f:
        f.write(readme)


if __name__ == "__main__":
    main()
