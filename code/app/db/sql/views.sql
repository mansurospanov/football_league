DROP VIEW IF EXISTS v_standings;
DROP VIEW IF EXISTS v_top_scorers;
DROP VIEW IF EXISTS v_players;
DROP VIEW IF EXISTS v_player_season;
DROP VIEW IF EXISTS v_matches;
DROP VIEW IF EXISTS v_match_events;

-- Турнирная таблица
CREATE VIEW v_standings AS
WITH results AS (
    SELECT home_team_id AS team_id, home_score AS gf, away_score AS ga
      FROM matches WHERE status = 'finished'
    UNION ALL
    SELECT away_team_id, away_score, home_score
      FROM matches WHERE status = 'finished'
)
SELECT t.team_id,
       t.name                                   AS team,
       COUNT(r.team_id)                         AS played,
       COUNT(*) FILTER (WHERE r.gf > r.ga)      AS wins,
       COUNT(*) FILTER (WHERE r.gf = r.ga)      AS draws,
       COUNT(*) FILTER (WHERE r.gf < r.ga)      AS losses,
       COALESCE(SUM(r.gf), 0)                   AS goals_for,
       COALESCE(SUM(r.ga), 0)                   AS goals_against,
       COALESCE(SUM(r.gf), 0) - COALESCE(SUM(r.ga), 0) AS goal_diff,
       COUNT(*) FILTER (WHERE r.gf > r.ga) * 3
         + COUNT(*) FILTER (WHERE r.gf = r.ga)  AS points
  FROM teams t
  LEFT JOIN results r ON r.team_id = t.team_id
 GROUP BY t.team_id, t.name
 ORDER BY points DESC, goal_diff DESC, goals_for DESC;

-- Бомбардиры
CREATE VIEW v_top_scorers AS
SELECT p.player_id,
       p.full_name                              AS player,
       t.name                                   AS team,
       COUNT(*)                                 AS goals,
       (SELECT COUNT(*) FROM goals a
         WHERE a.assist_player_id = p.player_id) AS assists
  FROM goals g
  JOIN players p ON p.player_id = g.player_id
  JOIN teams   t ON t.team_id   = p.team_id
 WHERE g.is_own_goal = FALSE
 GROUP BY p.player_id, p.full_name, t.name
 ORDER BY goals DESC, assists DESC, p.full_name;

-- Карточка игрока: характеристики, текущий рейтинг (OVR), потенциал, возраст
CREATE VIEW v_players AS
SELECT p.player_id, p.full_name, p.team_id, t.name AS team, t.color AS team_color,
       p.position, p.shirt_number, p.nationality, p.birth_date,
       EXTRACT(YEAR FROM age(p.birth_date))::int AS age,
       s.pace, s.shooting, s.passing, s.dribbling, s.defending, s.physical, s.potential,
       ROUND(CASE p.position
         WHEN 'FW' THEN s.pace*.2 + s.shooting*.35 + s.passing*.1 + s.dribbling*.2 + s.physical*.15
         WHEN 'MF' THEN s.pace*.1 + s.shooting*.15 + s.passing*.3 + s.dribbling*.3 + s.defending*.05 + s.physical*.1
         WHEN 'DF' THEN s.pace*.1 + s.passing*.1 + s.dribbling*.05 + s.defending*.45 + s.physical*.3
         ELSE          s.pace*.1 + s.passing*.1 + s.defending*.5 + s.physical*.3
       END)::int AS overall
  FROM players p
  JOIN teams t USING (team_id)
  JOIN player_stats s USING (player_id);

-- Статистика игрока за сезон (голы, передачи, карточки)
CREATE VIEW v_player_season AS
SELECT p.player_id,
       (SELECT COUNT(*) FROM goals g
         WHERE g.player_id = p.player_id AND g.is_own_goal = FALSE)        AS goals,
       (SELECT COUNT(*) FROM goals g
         WHERE g.assist_player_id = p.player_id)                           AS assists,
       (SELECT COUNT(*) FROM cards c
         WHERE c.player_id = p.player_id AND c.card_type = 'yellow')       AS yellow_cards,
       (SELECT COUNT(*) FROM cards c
         WHERE c.player_id = p.player_id AND c.card_type = 'red')          AS red_cards
  FROM players p;

-- Матчи с названиями команд
CREATE VIEW v_matches AS
SELECT m.match_id, m.tour, m.kickoff_at, m.status,
       m.home_team_id, h.name AS home, h.color AS home_color, h.stadium,
       m.away_team_id, a.name AS away, a.color AS away_color,
       m.home_score, m.away_score
  FROM matches m
  JOIN teams h ON h.team_id = m.home_team_id
  JOIN teams a ON a.team_id = m.away_team_id;

-- События матча: голы и карточки одним списком
-- team_id: для гола команда, которой засчитан гол; для карточки команда игрока
CREATE VIEW v_match_events AS
SELECT g.match_id, g.minute, 'goal'::text AS kind, g.goal_id AS event_id,
       g.player_id, p.full_name AS player, g.team_id,
       g.is_penalty, g.is_own_goal, ap.full_name AS assist, NULL::text AS card_type
  FROM goals g
  JOIN players p ON p.player_id = g.player_id
  LEFT JOIN players ap ON ap.player_id = g.assist_player_id
UNION ALL
SELECT c.match_id, c.minute, 'card'::text, c.card_id,
       c.player_id, p.full_name, p.team_id,
       FALSE, FALSE, NULL::text, c.card_type::text
  FROM cards c
  JOIN players p ON p.player_id = c.player_id;
