-- При первом запуске с пустым томом PostgreSQL создаёт таблицу для расходов сайта.
CREATE TABLE expenses (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kopeyki bigint NOT NULL CHECK (kopeyki > 0),
    category text NOT NULL,
    day date NOT NULL,
    comment varchar(300) NOT NULL DEFAULT ''
);

-- При изменении расходов старый ключ Redis перестаёт использоваться.
CREATE TABLE expense_cache_version (version uuid NOT NULL);
INSERT INTO expense_cache_version VALUES (gen_random_uuid());

CREATE FUNCTION update_cache_version() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    UPDATE expense_cache_version SET version = gen_random_uuid();
    RETURN NULL;
END;
$$;

CREATE TRIGGER expenses_changed AFTER INSERT OR UPDATE OR DELETE OR TRUNCATE ON expenses
FOR EACH STATEMENT EXECUTE FUNCTION update_cache_version();
