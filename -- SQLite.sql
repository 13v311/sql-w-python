-- SQLite

    SELECT Camera_ID, Address, Latitude, Longitude
    FROM RedCameras
    WHERE Address LIKE '%Archer%'
    ORDER BY Camera_ID ASC;