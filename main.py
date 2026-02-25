import sqlite3 
import matplotlib as plt
#import pandas as pd
dbConn = sqlite3.connect("chicago-traffic-cameras.db")
dbCursor = dbConn.cursor()

#the following are functions that are utilized to retrieve data from the database
#and turn the data into objects that can be easily manipulated and printed
#this relates to the objecttier and datattiers that we learned in class.
#retrieve functions are called first which then call get functions to directly
#access the database and return the data, which is then turned into objects 
#and returned to main for printing 
#there are only 3 classes.

def get_intersections(dbConn, intersection):
    sql = f"""SELECT Intersection_ID, Intersection FROM Intersections 
    WHERE Intersection LIKE \"{intersection}\"
    ORDER BY Intersection"""
    dbCursor.execute(sql)
    rows = dbCursor.fetchall()
    if(not rows):
        print("No intersections matching that name were found.")
    return rows

def retrieve_intersections(dbConn):
    intersection = input(f"Enter the name of the intersection to find (wildcards _ and % allowed):")
    print()
    rows = get_intersections(dbConn, intersection)

    I = []
    if(rows):
        for row in rows:
            one = Intersection(row[0],row[1])
            I.append(one)
    
    return I

def get_cameras(dbConn, intersection, camtype):
    sql = f"""SELECT Camera_ID, Address FROM {camtype} AS C
    INNER JOIN Intersections AS I ON C.Intersection_ID = I.Intersection_ID
    WHERE Intersection = \"{intersection}\"
    ORDER BY Camera_ID ASC;"""
    dbCursor.execute(sql)
    rows = dbCursor.fetchall()
    return rows

def retrieve_cameras(dbConn):
    intersection = input(f"Enter the name of the intersection (no wildcards allowed): ")
    print()
    reds = get_cameras(dbConn, intersection, 'RedCameras')
    speeds = get_cameras(dbConn, intersection, 'SpeedCameras')

    R = []
    S = []

    if(reds):
        for row in reds:
            one = Camera(row[0], row[1])
            R.append(one)

    if(speeds):
        for row in speeds:
            one = Camera(row[0], row[1])
            S.append(one)

    return R, S

def get_numviolations(dbConn, date, camtype, year = False, cam_id = ""):
    if(year):
        sql = f"""SELECT RedViolations.Camera_ID, strftime("%Y", Violation_Date) AS YEAR, SUM(Num_Violations) 
        FROM RedViolations 
        INNER JOIN RedCameras ON RedViolations.Camera_ID = RedCameras.Camera_ID
        WHERE RedViolations.Camera_ID = \"{cam_id}\"
        GROUP BY YEAR
        ORDER BY YEAR ASC; """
        dbCursor.execute(sql)
        rows = dbCursor.fetchall()
        if(not rows):
            sql = f"""SELECT SpeedViolations.Camera_ID, strftime("%Y", SpeedViolations.Violation_Date) AS YEAR, SUM(SpeedViolations.Num_Violations) 
            FROM SpeedViolations 

            WHERE SpeedViolations.Camera_ID = \"{cam_id}\"
            GROUP BY YEAR
            ORDER BY YEAR ASC; """
            dbCursor.execute(sql)
            rows = dbCursor.fetchall()
            if(not rows):
                print("No cameras matching that ID were found in the database.")
            else:
                print(f"Yearly Violations for Camera {cam_id}")
        else:
            print(f"Yearly Violations for Camera {cam_id}")
        return rows

    sql = f"""SELECT SUM(Num_Violations) FROM {camtype}
    WHERE Violation_Date = \"{date}\"; """
    dbCursor.execute(sql)
    row = dbCursor.fetchone()

    if(not row[0]) :
        one = Violations(0, date)
    else:
        one = Violations(row[0], date)
    return one

#places the number of red violations and speed violation from a specific date
#into the 'reds' and 'speeds' variables
def retrieve_numviolations(dbConn, yearly = False):
    if(yearly):
        cam_id = input(f"Enter a camera ID: ")
        print()
        all = get_numviolations(dbConn, "", "", 1, cam_id)
        V = []

        for row in all:
            one = Violations(int(row[2]), row[1])
            V.append(one)
        return V        
    
    date = input(f"Enter the date that you would like to look at (format should be YYYY-MM-DD): ")
    print()
    reds = get_numviolations(dbConn, date, 'RedViolations')
    speeds = get_numviolations(dbConn, date, 'SpeedViolations')

    return reds, speeds

def get_monthlyviolations(dbConn, year, cam_id):
    sql = f"""SELECT strftime("%m", SpeedViolations.Violation_Date) AS MONTH, 
    strftime("%Y", SpeedViolations.Violation_Date) AS YEAR, SUM(SpeedViolations.Num_Violations) 
    FROM SpeedViolations 

    WHERE SpeedViolations.Camera_ID = \"{cam_id}\" AND YEAR = \"{year}\"
    GROUP BY MONTH
    ORDER BY MONTH ASC; """
    dbCursor.execute(sql)
    rows = dbCursor.fetchall()
    if(not rows):
        sql = f"""SELECT strftime("%m", RedViolations.Violation_Date) AS MONTH, 
        strftime("%Y", RedViolations.Violation_Date) AS YEAR, SUM(RedViolations.Num_Violations) 
        FROM RedViolations 

        WHERE RedViolations.Camera_ID = \"{cam_id}\" AND YEAR = \"{year}\"
        GROUP BY MONTH
        ORDER BY MONTH ASC; """
        dbCursor.execute(sql)
        rows = dbCursor.fetchall()
    print(f"Monthly Violations for Camera {cam_id} in {year}")
    return rows

def retrieve_monthlyviolations(dbConn):
    cam_id = input(f"Enter a camera ID: ")
    print()
    sql = f"""SELECT Camera_ID FROM RedViolations 
    WHERE Camera_ID = \"{cam_id}\""""
    dbCursor.execute(sql)
    row = dbCursor.fetchone()
    if(not row):
        sql = f"""SELECT Camera_ID FROM SpeedViolations 
        WHERE Camera_ID = \"{cam_id}\""""
        dbCursor.execute(sql)
        row = dbCursor.fetchone()
        if(not row):
            print("No cameras matching that ID were found in the database.")
            return None, False
        
    sql = f"""SELECT Camera_ID FROM RedViolations"""
    year = input(f"Enter a year: ")
    print()
    all = get_monthlyviolations(dbConn, year, cam_id)
    V = []

    for row in all:
        one = Violations(row[2], row[0] + '/' + row[1])
        V.append(one)
    return V, True

def get_dailyviolations(dbConn, year, violationtype):
    sql = f"""SELECT strftime("%Y", Violation_Date) AS YEAR, strftime("%m", Violation_Date) AS MONTH,
    strftime("%d", Violation_Date) AS DAY, SUM(Num_Violations)
    FROM {violationtype} 
    WHERE YEAR = \"{year}\"
    GROUP BY MONTH, DAY
    ORDER BY MONTH ASC, DAY ASC
    LIMIT 5; """
    dbCursor.execute(sql)
    upperrows = dbCursor.fetchall()

    sql = f"""SELECT strftime("%Y", Violation_Date) AS YEAR, strftime("%m", Violation_Date) AS MONTH,
    strftime("%d", Violation_Date) AS DAY, SUM(Num_Violations)
    FROM {violationtype}
    WHERE YEAR = \"{year}\"
    GROUP BY MONTH, DAY
    ORDER BY MONTH DESC, DAY DESC
    LIMIT 5; """
    dbCursor.execute(sql)
    lowerrows = dbCursor.fetchall()

    return upperrows, lowerrows

def retrieve_dailyviolations(dbConn):
    year = input("Enter a year: ")
    print()
    
    UpperR = []
    LowerR = []
    UpperS = []
    LowerS = []
    upperredrows, lowerredrows = get_dailyviolations(dbConn, year, "RedViolations")
    upperspeedrows, lowerspeedrows = get_dailyviolations(dbConn, year, "SpeedViolations")

    for row in upperredrows:
        one = Violations(row[3], row[0] + '-' + row[1] +'-' + row[2])
        UpperR.append(one)
    i = len(lowerredrows) - 1
    while(i >= 0):
        one = Violations(lowerredrows[i][3], lowerredrows[i][0] + '-' + lowerredrows[i][1] + '-' + lowerredrows[i][2])
        LowerR.append(one)
        i-= 1
    for row in upperspeedrows:
        one = Violations(row[3], row[0] + '-' + row[1] + '-' + row[2])
        UpperS.append(one)
    i = len(lowerspeedrows) - 1
    while(i >= 0):
        one = Violations(lowerspeedrows[i][3], lowerspeedrows[i][0] + '-' + lowerspeedrows[i][1] + '-' + lowerspeedrows[i][2])
        LowerS.append(one)
        i-= 1

    return UpperR, LowerR, UpperS, LowerS

def get_numcameras(dbConn, camtype):
    sql=f"""SELECT I.Intersection, C.Intersection_ID, COUNT(C.Intersection_ID) 
    FROM {camtype} AS C
    INNER JOIN Intersections AS I ON C.Intersection_ID = I.Intersection_ID
    GROUP BY C.Intersection_ID
    ORDER BY COUNT(C.Intersection_ID) DESC, C.Intersection_ID DESC; """
    dbCursor.execute(sql)
    rows = dbCursor.fetchall()

    return rows

def retrieve_numcameras(dbConn):
    reds = get_numcameras(dbConn, "RedCameras")
    speeds = get_numcameras(dbConn, "SpeedCameras")

    R = []
    S = []

    if(reds):
        for row in reds:
            one = Intersection(row[1], row[0], int(row[2]))
            R.append(one)

    if(speeds):
        for row in speeds:
            one = Intersection(row[1], row[0], int(row[2]))
            S.append(one)

    return R, S
    
def get_numviolationsint(dbConn, year, camtype, violationtype):
    sql = f"""SELECT I.Intersection, I.Intersection_ID, SUM(Num_Violations) 
    FROM \"{violationtype}\" AS V
    INNER JOIN \"{camtype}\" AS C ON V.Camera_ID = C.Camera_ID 
    INNER JOIN Intersections AS I ON C.Intersection_ID = I.Intersection_ID
    WHERE Violation_Date LIKE \"{year}%\"
    GROUP BY I.Intersection
    ORDER BY SUM(Num_Violations) DESC, I.Intersection_ID DESC; """
    dbCursor.execute(sql)
    rows = dbCursor.fetchall()

    return rows

def retrieve_numviolationsint(dbConn):
    year = input(f"Enter the year that you would like to analyze: ")
    print()
    reds = get_numviolationsint(dbConn, year, 'RedCameras', 'RedViolations')
    speeds = get_numviolationsint(dbConn, year, 'SpeedCameras', 'SpeedViolations')

    R = []
    S = []

    print()


    if(reds):
        for row in reds:
            one = Intersection(row[1], row[0], int(row[2]))
            R.append(one)

    if(speeds):
        for row in speeds:
            one = Intersection(row[1], row[0], int(row[2]))
            S.append(one)

    return R, S, year

def get_latlong(dbConn, street, camtype):
    sql = f"""
    SELECT Camera_ID, Address, Latitude, Longitude
    FROM {camtype}
    WHERE Address LIKE \"%{street}%\"
    ORDER BY Camera_ID ASC; """
    dbCursor.execute(sql)
    rows = dbCursor.fetchall()

    return rows

def retrieve_latlong(dbConn):
    street =  input("Enter a street name: ")

    reds = get_latlong(dbConn, street, "RedCameras")
    speeds = get_latlong(dbConn, street, "SpeedCameras")

    if(not reds and not speeds):
        print("\nThere are no cameras located on that street.")
        return None, None, False
    
    R = []
    S = []
    if(reds):
        for row in reds:
            one = Camera(row[0], row[1] + " (" + str(row[2]) + ", " + str(row[3]) + ")")
            R.append(one)
    if(speeds):
        for row in speeds:
            one = Camera(row[0], row[1] + " (" + str(row[2]) + ", " + str(row[3]) + ")")
            S.append(one)

    print(f'\n\nList of Cameras Located on Street: {street}')

    return R, S, True

#an intersection class 
class Intersection:

    def __init__(self, id, name, num_cameras = None):
        self.Intersection_ID = id
        self.Intersection_Name = name

        if(not (num_cameras == None)):
            self.Num_Cameras = num_cameras


    def get_num(self):
        return self.Num_Cameras

    def output(self):
        print(self.Intersection_ID, ":", self.Intersection_Name)

    def output_cams(self, percentage = 0):
        print(f"  {self.Intersection_Name} ({self.Intersection_ID}) : {self.Num_Cameras:,} ({percentage:.3f}%)")

#necessary camera class
class Camera:
    def __init__(self, id, address):
        self.Camera_ID = id
        self.Camera_Address = address

    def output(self):
        print(f"    {self.Camera_ID} :  {self.Camera_Address}")

#necessary Violations class 
class Violations:
    def __init__(self, num, date):
        self.Num_Violations = num
        self.Violation_Date = date

    def get_num(self):
        return self.Num_Violations

    def output(self, percentage = 0):
        if(percentage):
            print(f"{self.Num_Violations:,} ({percentage:.3f}%)")
        else:
            print(f"{self.Num_Violations:,}")

    def date_output(self):
        print(f"{self.Violation_Date} : {self.Num_Violations:,}")

    def date_output2(self):
        print(f"{self.Violation_Date} {self.Num_Violations}")


sql = "SELECT COUNT(Camera_ID) FROM RedCameras;"
dbCursor.execute(sql)

row = dbCursor.fetchone()

print("Project 2: Chicago Traffic Camera Analysis")
print("CS 341, Spring 2026\n")
print("This application allows you to analyze various")
print("aspects of the Chicago traffic camera database.\n")
print("General Statistics:")
#remember to include indents in the following stats
print("  Number of Red Light Cameras:", row[0])

#finding number of speed camera
sql = "SELECT COUNT(Camera_ID) FROM SpeedCameras;"
dbCursor.execute(sql)

row = dbCursor.fetchone()
print("  Number of Speed Cameras:", row[0])

#finding number of red light violation entries
sql = "SELECT COUNT(Num_Violations) FROM RedViolations;"
dbCursor.execute(sql)

row = dbCursor.fetchone()
print("  Number of Red Light Camera Violation Entries:", f"{row[0]:,}")

#finding number of speed camera violation entries
sql = "SELECT COUNT(Num_Violations) FROM SpeedViolations;"
dbCursor.execute(sql)

row = dbCursor.fetchone()
print("  Number of Speed Camera Violation Entries:", f"{row[0]:,}")

#finding range of dates
sql = "SELECT MIN(Violation_Date) FROM SpeedViolations;"
dbCursor.execute(sql)
min_date = dbCursor.fetchone()

sql = "SELECT MAX(Violation_Date) FROM SpeedViolations;"
dbCursor.execute(sql)
max_date = dbCursor.fetchone()

print("  Range of Dates in the Database:", min_date[0], "-", max_date[0])

#finding number of red light camera violations
sql = "SELECT SUM(Num_Violations) FROM RedViolations;"
dbCursor.execute(sql)

row = dbCursor.fetchone()
print("  Total Number of Red Light Camera Violations:", f"{row[0]:,}")

#finding number of speed camera violations
sql = "SELECT SUM(Num_Violations) FROM SpeedViolations;"
dbCursor.execute(sql)

row = dbCursor.fetchone()
print("  Total Number of Speed Camera Violations:", f"{row[0]:,}")

choice = ''
#this loop is where main menu is selected and where program continues to
#return to for each command until the user decides to exit the program.
while(choice != 'x'):
    print("\nSelect a menu option: ")
    print("  1. Find an intersection by name")
    print('  2. Find all cameras at an intersection')
    print("  3. Percentage of violations for a specific date")
    print("  4. Number of cameras at each intersection")
    print("  5. Number of violations at each intersection, given a year")
    print("  6. Number of violations by year, given a camera ID")
    print("  7. Number of violations by month, given a camera ID and year")
    print("  8. Compare the number of red light and speed violations, given a year")
    print("  9. Find cameras located on a street")
    print("or x to exit the program.")
    choice = input("Your choice --> ")
    print()
    digit = choice.isdigit()


    if((digit == False and choice != 'x')) :
        print("Error, unknown command, try again...")
        continue
    elif(choice == 'x') :
        print("Exiting program.")
        break

    choiceAsNum = 11
    if (digit) :
        choiceAsNum = int(choice)

    if(choiceAsNum <= 0 or choiceAsNum > 9) :
        print("Error, unknown command, try again...")
        continue

    #huge if case statement for each command
    if(choiceAsNum == 1): #command 1
        intersections = retrieve_intersections(dbConn)
        if(intersections):
            for i in intersections:
                Intersection.output(i)

    elif(choiceAsNum == 2): #command 2
        red_cameras, speed_cameras = retrieve_cameras(dbConn) 
        if(not red_cameras):
            print('\nNo red light cameras found at that intersection.')

        if(red_cameras):
            print("Red Light Cameras:")
            for r in red_cameras:
                Camera.output(r)

        if(not speed_cameras):
            print('\nNo speed cameras found at that intersection.')

        if(speed_cameras):
            print("\nSpeed Cameras:")
            for s in speed_cameras:
                Camera.output(s)

    elif(choiceAsNum == 3): #command 3
        red_violations, speed_violations = retrieve_numviolations(dbConn)

        if(Violations.get_num(red_violations) and Violations.get_num(speed_violations)):
            total_violations = Violations.get_num(red_violations) + Violations.get_num(speed_violations)
            print('Number of Red Light Violations: ', end="")
            Violations.output(red_violations, (Violations.get_num(red_violations)/total_violations)*100)

            print('Number of Speed Violations: ', end="")
            Violations.output(speed_violations, (Violations.get_num(speed_violations)/total_violations)*100)

            print(f"Total Number of Violations: {total_violations:,}")
        elif(Violations.get_num(red_violations) > 0):
            total_violations = Violations.get_num(red_violations)

            print('Number of Red Light Violations: ', end="")
            Violations.output(red_violations)
            print(f"Total Number of Violations: {total_violations:,}")
        elif(Violations.get_num(speed_violations) > 0):
            total_violations = Violations.get_num(speed_violations)

            print('Number of Speed Violations: ', end="")
            Violations.output(speed_violations)
            print(f"Total Number of Violations: {total_violations:,}")
        else:
            print('No violations on record for that date.')

    elif(choiceAsNum == 4):
        red_intersection, speed_intersection = retrieve_numcameras(dbConn)

        total_numredcam = 0
        total_numspeedcam = 0

        for intersection in red_intersection:
            total_numredcam += Intersection.get_num(intersection)

        for intersection in speed_intersection:
            total_numspeedcam += Intersection.get_num(intersection)


        print("Number of Red Light Cameras at Each Intersection")
        if(red_intersection):
            for intersection in red_intersection:
                Intersection.output_cams(intersection, (Intersection.get_num(intersection) / total_numredcam)*100)

        print()

        print("Number of Speed Cameras at Each Intersection")
        if(speed_intersection):
            for intersection in speed_intersection:
                Intersection.output_cams(intersection, (Intersection.get_num(intersection) / total_numspeedcam)*100)

    elif(choiceAsNum == 5):
        red_intersection, speed_intersection, year = retrieve_numviolationsint(dbConn)
        print()



        total_redviolations = 0
        total_speedviolations = 0
        for intersection in red_intersection:
                total_redviolations += Intersection.get_num(intersection)
        
        for intersection in speed_intersection:
                total_speedviolations += Intersection.get_num(intersection)
            
        print(f"Number of Red Light Violations at Each Intersection for {year}")
        if(not red_intersection):
            print("No red light violations on record for that year.")
        for intersection in red_intersection:
            Intersection.output_cams(intersection, (Intersection.get_num(intersection) / total_redviolations)*100)
        if(red_intersection):
            print(f"Total Red Light Violations in {year} : {total_redviolations:,}")
        print()

        print(f"Number of Speed Violations at Each Intersection for {year}")
        if(not speed_intersection):
            print("No speed violations on record for that year.")
        for intersection in speed_intersection:
            Intersection.output_cams(intersection, (Intersection.get_num(intersection) / total_speedviolations)*100)
        if(speed_intersection):
            print(f"Total Speed Violations in {year} : {total_speedviolations:,}")
        print()

    elif(choiceAsNum == 6):
        violations_by_year = retrieve_numviolations(dbConn, 1)
        if(violations_by_year):
            for v in violations_by_year:
                Violations.date_output(v)
        
            plot = input("\nPlot? (y/n)")
            if(plot == 'y'):
                print()

    elif(choiceAsNum == 7):
        foundyear = True
        monthly_violations, foundyear = retrieve_monthlyviolations(dbConn)
        if(monthly_violations):
            for v in monthly_violations:
                Violations.date_output(v)

        if(foundyear):
            plot = input("\nPlot? (y/n)")
            if(plot == 'y'):
                print()

    elif(choiceAsNum == 8):
        foundyear = True
        uredvio, lredvio, uspeedvio, lspeedvio = retrieve_dailyviolations(dbConn)
        print("Red Light Violations: ")
        for vio in uredvio:
            Violations.date_output2(vio)
        for vio in lredvio:
            Violations.date_output2(vio)
        print("Speed Violations: ")
        for vio in uspeedvio:
            Violations.date_output2(vio)
        for vio in lspeedvio:
            Violations.date_output2(vio)


        print()
        plot = input("Plot? (y/n)")
        if(plot == 'y'):
            print()

    elif(choiceAsNum == 9):
        foundstreet = True
        red_cameras, speed_cameras, foundstreet = retrieve_latlong(dbConn)
        
        if(not red_cameras and not speed_cameras):
            continue

        print(" Red Light Cameras:")
        if(red_cameras):
            for r in red_cameras:
                Camera.output(r)

    
        print(" Speed Cameras:")
        if(speed_cameras):
            for s in speed_cameras:
                Camera.output(s)

        if(foundstreet):
            plot = input("\nPlot? (y/n)")
            if(plot == 'y'):
                print()