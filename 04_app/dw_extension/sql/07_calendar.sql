-- Sustituir los parámetros por fechas derivadas del origen y zona acordada.
-- Ejecución por SQLAlchemy; los parámetros no son instrucciones psql.
INSERT INTO staging_v2.dim_tiempo
SELECT d::date, extract(day FROM d)::smallint, extract(isodow FROM d)::smallint,
       (ARRAY['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'])[extract(isodow FROM d)::int],
       extract(week FROM d)::smallint, extract(isoyear FROM d)::integer,
       extract(month FROM d)::smallint,
       (ARRAY['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'])[extract(month FROM d)::int],
       extract(quarter FROM d)::smallint, extract(year FROM d)::integer
FROM generate_series(CAST(:fecha_inicio AS date), CAST(:fecha_fin AS date), interval '1 day') AS d;
