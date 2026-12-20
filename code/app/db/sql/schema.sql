DROP TABLE IF EXISTS player_stats, cards, goals, matches, players, users, teams CASCADE;

CREATE TABLE teams (
    team_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name          VARCHAR(80)  NOT NULL UNIQUE,
    city          VARCHAR(80)  NOT NULL,
    stadium       VARCHAR(120),
    founded_year  SMALLINT CHECK (founded_year BETWEEN 1850 AND 2100),
    color         CHAR(7) NOT NULL DEFAULT '#0F3D2E'
);

CREATE TABLE players (
    player_id     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    team_id       INTEGER NOT NULL REFERENCES teams(team_id) ON DELETE RESTRICT,
    full_name     VARCHAR(120) NOT NULL,
    position      CHAR(2) NOT NULL CHECK (position IN ('GK', 'DF', 'MF', 'FW')),
    shirt_number  SMALLINT NOT NULL CHECK (shirt_number BETWEEN 1 AND 99),
    birth_date    DATE,
    nationality   VARCHAR(60) NOT NULL DEFAULT 'Казахстан',
    UNIQUE (team_id, shirt_number)
);

CREATE TABLE matches (
    match_id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tour          SMALLINT NOT NULL CHECK (tour >= 1),
    kickoff_at    TIMESTAMP NOT NULL,
    home_team_id  INTEGER NOT NULL REFERENCES teams(team_id) ON DELETE RESTRICT,
    away_team_id  INTEGER NOT NULL REFERENCES teams(team_id) ON DELETE RESTRICT,
    home_score    SMALLINT CHECK (home_score BETWEEN 0 AND 30),
    away_score    SMALLINT CHECK (away_score BETWEEN 0 AND 30),
    status        VARCHAR(10) NOT NULL DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'finished')),
    CONSTRAINT matches_different_teams CHECK (home_team_id <> away_team_id),
    CONSTRAINT matches_unique_pair UNIQUE (home_team_id, away_team_id)
);

CREATE TABLE goals (
    goal_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    match_id      INTEGER NOT NULL REFERENCES matches(match_id) ON DELETE CASCADE,
    player_id     INTEGER NOT NULL REFERENCES players(player_id) ON DELETE RESTRICT,
    team_id       INTEGER NOT NULL REFERENCES teams(team_id) ON DELETE RESTRICT,
    minute        SMALLINT NOT NULL CHECK (minute BETWEEN 1 AND 130),
    is_penalty    BOOLEAN NOT NULL DEFAULT FALSE,
    is_own_goal   BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE cards (
    card_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    match_id      INTEGER NOT NULL REFERENCES matches(match_id) ON DELETE CASCADE,
    player_id     INTEGER NOT NULL REFERENCES players(player_id) ON DELETE RESTRICT,
    minute        SMALLINT NOT NULL CHECK (minute BETWEEN 1 AND 130),
    card_type     VARCHAR(6) NOT NULL CHECK (card_type IN ('yellow', 'red'))
);

CREATE TABLE users (
    user_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username      VARCHAR(40) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          VARCHAR(10) NOT NULL CHECK (role IN ('admin', 'referee', 'viewer')),
    created_at    TIMESTAMP NOT NULL DEFAULT now()
);



CREATE TABLE player_stats (
    player_id INTEGER PRIMARY KEY REFERENCES players(player_id) ON DELETE CASCADE,
    pace      SMALLINT NOT NULL CHECK (pace      BETWEEN 1 AND 99),
    shooting  SMALLINT NOT NULL CHECK (shooting  BETWEEN 1 AND 99),
    passing   SMALLINT NOT NULL CHECK (passing   BETWEEN 1 AND 99),
    dribbling SMALLINT NOT NULL CHECK (dribbling BETWEEN 1 AND 99),
    defending SMALLINT NOT NULL CHECK (defending BETWEEN 1 AND 99),
    physical  SMALLINT NOT NULL CHECK (physical  BETWEEN 1 AND 99),
    potential SMALLINT NOT NULL CHECK (potential BETWEEN 1 AND 99)
);