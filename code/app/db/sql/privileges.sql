REVOKE ALL ON ALL TABLES IN SCHEMA public FROM league_admin, league_referee, league_viewer;

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO league_admin;

GRANT SELECT ON ALL TABLES IN SCHEMA public TO league_referee;
REVOKE ALL ON users FROM league_referee;
GRANT INSERT ON goals, cards TO league_referee;
GRANT UPDATE (home_score, away_score, status) ON matches TO league_referee;

GRANT SELECT ON teams, players, matches,
                v_standings, v_top_scorers, v_players,
                v_player_season, v_matches, v_match_events
   TO league_viewer;
