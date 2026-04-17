# Chicago Traffic Camera Activity - Database Analysis

##### This was my second project in CS 341, a class I took during the Spring 2026 semester where we learned to use programming languages that are meant for specific situations.
##### In particular, SQL was the first language we looked at, understanding its high usability for databases, and we realized that combining it with Python makes it even greater.


### The Database
 This database provides information on all traffic cameras in Chicago (for red lights and speed). The description of the database and tables are included below:
 The Intersections table gives all the intersections at which a camera is located. There could be a red light camera or a speed camera at one intersection – or even both types of cameras! An intersection may have more than one camera (in fact, this is usually the case).
 The RedCameras table provides information on all the red light cameras in Chicago.
 The SpeedCameras table provides information on all the speed cameras in Chicago.
 The RedViolations table denotes the number of violations that occurred each day for each red light camera.
 The SpeedViolations table denotes the number of violations that occurred each day for each speed camera.

 You'll also notice some common aspects of some of the tables, as in they will share certain columns, like the Camera_ID, VIolation_Date, etc., if you take a closer look at the different tables.

### Coding / Tech Stack
I utilized Python with the sqlite3 package. You'll notice a testing.sql file which I used to test my sql queries with a VSCode extension, before implementing the query in the main.py file.

### How to Run
As long as you have python installed, along with a python extension in VSCode and the appropriate packages, you should be able to run this just from the main.py file. If you want to test your sqlite code, use the testing.sql file with an appropriate VSCode extension.

