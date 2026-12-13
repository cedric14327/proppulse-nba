from flask import Flask, jsonify, render_template
from nba_api.stats.static import players, teams
from nba_api.stats.endpoints import leaguedashplayerstats
from nba_api.stats.library.http import NBAStatsHTTP
import pandas as pd
import time

app = Flask(__name__)

# NBA stats endpoints are public but unofficial and may rate-limit/block hosted requests.
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/players")
def get_players():
    try:
        # All active players from the nba_api static player directory.
        active = players.get_active_players()
        return jsonify({"players": active, "source": "nba_api"})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

@app.route("/api/season-stats")
def season_stats():
    season = "2026-27"
    try:
        result = leaguedashplayerstats.LeagueDashPlayerStats(
            season=season,
            season_type_all_star="Regular Season",
            per_mode_detailed="PerGame",
            timeout=30
        )
        frame = result.get_data_frames()[0]
        keep = ["PLAYER_ID", "PLAYER_NAME", "TEAM_ABBREVIATION", "GP", "MIN",
                "PTS", "REB", "AST", "STL", "BLK", "FG_PCT", "FG3_PCT", "FT_PCT"]
        keep = [c for c in keep if c in frame.columns]
        data = frame[keep].where(pd.notnull(frame[keep]), None).to_dict(orient="records")
        return jsonify({"season": season, "stats": data, "source": "NBA Stats via nba_api"})
    except Exception as exc:
        return jsonify({"error": "NBA Stats could not be reached right now. The public NBA endpoint may be temporarily blocking requests.", "detail": str(exc)}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
