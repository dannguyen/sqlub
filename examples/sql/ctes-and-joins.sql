WITH
Vehicles AS (
  SELECT *
  FROM
    Thevehicletable
)

, Crashes AS (
  SELECT *
  FROM
    Srcdata
  WHERE
    Category = 'crash'
    AND CAST(Injuries AS NUMERIC) > 1
    AND CAST(Victims AS NUMERIC) <> 0
  ORDER BY
    Crash_date DESC
  LIMIT 5
)

, Farms AS (
  SELECT
    Id AS Farm_id
    , Name AS Farm_name
    , Region
    , Zipcode
    , ROUND(Dogs + Cats / Chickens, 1)
    + COALESCE(Horses, Goats)
    + COALESCE(Hogs, 999)
      AS Livestock
  FROM
    Farmdata
)

SELECT
  Fx.Region
  , Fx.Zipcode
  , SUM(Injuries) AS Injuries
  , SUM(Victims) AS Victims
  , COUNT(DISTINCT Vx.Model) AS Unique_models
FROM
  Farms AS Fx
LEFT OUTER JOIN
  Crashes
    AS Cx
  ON Fx.Crash_record_id = Cx.Crash_record_id
INNER JOIN
  Vehicles
    AS Vx
ON
  Fx.Region = Vx.Region
  AND Cx.Crash_id = Vx.Crash_id
GROUP BY
  Region
  , Zipcode
ORDER BY
  Region ASC
  , Zipcode DESC
