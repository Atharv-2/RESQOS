
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    """Connect to the RESQOS PostgreSQL database."""

    database_url = os.getenv("DATABASE_URL")

    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT", "5432")
    )


def get_resource_summary():
    """Return live resource counts from PostgreSQL."""

    query = """
        SELECT
            (SELECT COUNT(*) FROM public.emergency_police)
                AS police,

            (SELECT COUNT(*) FROM public.emergency_hospitals)
                AS hospitals,

            (SELECT COUNT(*) FROM public.emergency_townhalls)
                AS emergency_facilities
    """

    conn = get_db_connection()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query)
            return dict(cur.fetchone())
    finally:
        conn.close()


def get_resource_districts():
    """Return the Uttarakhand districts available in PostGIS."""

    query = """
        SELECT district_name
        FROM public.uttarakhand_district_boundaries
        ORDER BY district_name;
    """

    conn = get_db_connection()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query)
            return [row["district_name"] for row in cur.fetchall()]
    finally:
        conn.close()


def get_district_resources(district_name):
    """Return police, hospitals and townhalls for a district."""

    conn = get_db_connection()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:

            # Police records
            police_query = """
                SELECT
                    p.gid,
                    COALESCE(
                        NULLIF(p.name, ''),
                        NULLIF(p."name:en", ''),
                        'Unnamed'
                    ) AS name,
                    p.amenity AS type,
                    p.operator,
                    p.description,
                    p."addr:street" AS street,
                    p."addr:city" AS city,
                    ST_Y(p.way) AS latitude,
                    ST_X(p.way) AS longitude,
                    b.district_name AS district
                FROM public.emergency_police p
                JOIN public.uttarakhand_district_boundaries b
                    ON ST_Covers(b.geom, p.way)
                WHERE LOWER(b.district_name) = LOWER(%s)
                ORDER BY name;
            """

            cur.execute(police_query, (district_name,))
            police = [dict(row) for row in cur.fetchall()]

            # Hospital records
            # Spatial district is preferred.
            # For points just outside a boundary, use the nearest
            # district only when the original district agrees.
            hospital_query = """
                SELECT
                    h.gid,
                    COALESCE(
                        NULLIF(h.name, ''),
                        NULLIF(h."name:en", ''),
                        'Unnamed'
                    ) AS name,
                    h.amenity AS type,
                    h.healthcare,
                    h."healthcare:speciality" AS speciality,
                    h.phone,
                    h.operator,
                    h."addr:street" AS street,
                    h."addr:city" AS city,
                    h."addr:district" AS original_district,
                    ST_Y(h.way) AS latitude,
                    ST_X(h.way) AS longitude,
                    COALESCE(
                        spatial.district_name,
                        CASE
                            WHEN nearest.distance_m <= 1000
                            AND LOWER(
                                REPLACE(
                                    TRIM(h."addr:district"),
                                    ' ',
                                    ''
                                )
                            ) = LOWER(
                                REPLACE(
                                    TRIM(nearest.district_name),
                                    ' ',
                                    ''
                                )
                            )
                            THEN nearest.district_name
                            ELSE NULL
                        END
                    ) AS district
                FROM public.emergency_hospitals h

                LEFT JOIN public.uttarakhand_district_boundaries spatial
                    ON ST_Covers(spatial.geom, h.way)

                CROSS JOIN LATERAL (
                    SELECT
                        b.district_name,
                        ST_Distance(
                            b.geom::geography,
                            h.way::geography
                        ) AS distance_m
                    FROM public.uttarakhand_district_boundaries b
                    ORDER BY ST_Distance(
                        b.geom::geography,
                        h.way::geography
                    )
                    LIMIT 1
                ) nearest

                WHERE LOWER(
                    COALESCE(
                        spatial.district_name,
                        CASE
                            WHEN nearest.distance_m <= 1000
                            AND LOWER(
                                REPLACE(
                                    TRIM(h."addr:district"),
                                    ' ',
                                    ''
                                )
                            ) = LOWER(
                                REPLACE(
                                    TRIM(nearest.district_name),
                                    ' ',
                                    ''
                                )
                            )
                            THEN nearest.district_name
                            ELSE NULL
                        END
                    )
                ) = LOWER(%s)

                ORDER BY name;
            """

            cur.execute(hospital_query, (district_name,))
            hospitals = [dict(row) for row in cur.fetchall()]

            # Townhall records (Emergency Facilities)
            townhall_query = """
                SELECT
                    t.gid,
                    COALESCE(
                        NULLIF(t.name, ''),
                        'Unnamed'
                    ) AS name,
                    t.amenity AS type,
                    t."addr:city" AS city,
                    t."addr:district" AS original_district,
                    ST_Y(t.way) AS latitude,
                    ST_X(t.way) AS longitude,
                    b.district_name AS district
                FROM public.emergency_townhalls t
                JOIN public.uttarakhand_district_boundaries b
                    ON ST_Covers(b.geom, t.way)
                WHERE LOWER(b.district_name) = LOWER(%s)
                ORDER BY name;
            """

            cur.execute(townhall_query, (district_name,))
            emergency_facilities = [
                dict(row) for row in cur.fetchall()
            ]

            return {
                "district": district_name,
                "police": police,
                "hospitals": hospitals,
                "emergency_facilities": emergency_facilities,
                "counts": {
                    "police": len(police),
                    "hospitals": len(hospitals),
                    "emergency_facilities": len(emergency_facilities)
                }
            }

    finally:
        conn.close()

if __name__ == "__main__":
    print("Testing RESQOS Resources API module...")

    try:
        print("\nResource Summary:")
        print(get_resource_summary())

        print("\nAvailable Districts:")
        print(get_resource_districts())

        print("\nTesting Dehradun Resources:")
        print(get_district_resources("Dehradun"))

    except Exception as e:
        print("Error:", e)