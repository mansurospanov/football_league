-- Индексы для внешних ключей и частых фильтров.
-- matches(home_team_id) и players(team_id) отдельных индексов не требуют:
-- их уже покрывают UNIQUE (home_team_id, away_team_id) и UNIQUE (team_id, shirt_number).
CREATE INDEX IF NOT EXISTS idx_matches_away   ON matches(away_team_id);
CREATE INDEX IF NOT EXISTS idx_matches_status ON matches(status, tour);
CREATE INDEX IF NOT EXISTS idx_goals_match    ON goals(match_id);
CREATE INDEX IF NOT EXISTS idx_goals_player   ON goals(player_id);
CREATE INDEX IF NOT EXISTS idx_goals_assist   ON goals(assist_player_id);
CREATE INDEX IF NOT EXISTS idx_goals_team     ON goals(team_id);
CREATE INDEX IF NOT EXISTS idx_cards_match    ON cards(match_id);
CREATE INDEX IF NOT EXISTS idx_cards_player   ON cards(player_id);
ANALYZE;
