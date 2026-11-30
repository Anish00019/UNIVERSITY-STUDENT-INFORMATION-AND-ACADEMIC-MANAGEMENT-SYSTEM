"""Report content for the UniSIMS mini project report.

The content is a plain list of blocks shared by the DOCX and the PDF
builders (see build_report.py). Inline markup: **bold** and `code`.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
APP = os.path.join(ROOT, 'university_management')
REPORT = os.path.join(ROOT, 'docs', 'report')
SHOTS = os.path.join(REPORT, 'screenshots')
DIAGRAMS = os.path.join(REPORT, 'diagrams')

TITLE = 'University Student Information and Academic Management System'
SHORT = 'UniSIMS'
STUDENT = 'Anish Kumar'
REGNO = '20241BCA0215'
CLASS = '5BCA02'
GUIDE = 'Dr. Jothish.C'
MONTH = 'November 2026'


def read(rel):
    with open(os.path.join(APP, rel), encoding='utf-8') as fh:
        return fh.read().rstrip('\n')


def excerpt(rel, start, end, occurrence=1):
    """Return (first_line_number, text) of the lines from `start` to `end` (inclusive)."""
    lines = read(rel).split('\n')
    seen = 0
    for i, line in enumerate(lines):
        if start in line:
            seen += 1
            if seen == occurrence:
                for j in range(i, len(lines)):
                    hit = (lines[j] == end[1:]) if end.startswith('^') else (end in lines[j])
                    if hit and j > i:
                        return i + 1, '\n'.join(lines[i:j + 1])
    raise ValueError(f'excerpt not found in {rel}: {start!r} .. {end!r}')


def snippet(rel, lang, start, end, occurrence=1):
    first, text = excerpt(rel, start, end, occurrence)
    return ('code', lang, text, {'title': f'{rel} (from line {first})', 'start': first})


LANG = {'.php': 'html+php', '.css': 'css', '.js': 'javascript', '.sql': 'mysql', '.xml': 'xml', '.htaccess': 'apacheconf'}

SOURCE_FILES = [
    ('database/university_management.sql', 'Creates the database, both tables and the sample data.'),
    ('db.php', 'Database connection using MySQLi; loads the helper functions.'),
    ('includes/functions.php', 'Common helpers: session, security (escaping, CSRF), flash messages, validation, XML synchronisation and icons.'),
    ('includes/header.php', 'Page header: sidebar navigation and top navigation bar (included by every inner page).'),
    ('includes/footer.php', 'Page footer and JavaScript include.'),
    ('includes/student_form.php', 'Shared form used by both the Add Student and Edit Student pages.'),
    ('index.php', 'Login page - the first page of the application.'),
    ('register.php', 'New user registration.'),
    ('dashboard.php', 'Dashboard with statistics, recent students, semester information and quick links.'),
    ('add_student.php', 'Add a new student (CREATE).'),
    ('view_students.php', 'List, search and filter students (READ).'),
    ('edit_student.php', 'Update an existing student (UPDATE).'),
    ('delete_student.php', 'Delete a student after confirmation (DELETE).'),
    ('xml_view.php', 'Student Records - XML View (reads students.xml with SimpleXML).'),
    ('logout.php', 'Destroys the session and returns to the login page.'),
    ('assets/js/script.js', 'Client-side validation, live table filter, password toggle, mobile menu.'),
    ('assets/css/style.css', 'Complete styling and responsive design (navy, white and light blue theme).'),
    ('students.xml', 'XML copy of the student records (regenerated automatically from MySQL).'),
    ('includes/.htaccess', 'Blocks direct browser access to the includes folder (database/.htaccess is identical).'),
]

FOLDER_TREE = """university_management/
|-- index.php                 Login page (first page)
|-- register.php              New user registration
|-- dashboard.php             Main dashboard
|-- add_student.php           Add student            (CREATE)
|-- view_students.php         List + search students (READ)
|-- edit_student.php          Edit student           (UPDATE)
|-- delete_student.php        Delete student         (DELETE)
|-- xml_view.php              Student Records - XML View
|-- logout.php                Logout
|-- db.php                    Database connection (MySQLi)
|-- students.xml              XML student data (auto-synchronised)
|-- includes/
|   |-- functions.php         Sessions, CSRF, validation, XML sync
|   |-- header.php            Sidebar + top navigation bar
|   |-- footer.php            Page footer + script include
|   |-- student_form.php      Shared Add / Edit student form
|   `-- .htaccess             Blocks direct access
|-- assets/
|   |-- css/style.css         Styling and responsive design
|   `-- js/script.js          Client-side validation and interactivity
`-- database/
    |-- university_management.sql   Database, tables and sample data
    `-- .htaccess"""

XML_STRUCTURE = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Student records - automatically synchronised with the MySQL database -->
<students generated="2026-11-30 10:49:22" total="8">
  <student id="9">
    <register_number>20241BCA0215</register_number>
    <student_name>Anish Kumar</student_name>
    <course>BCA</course>
    <semester>5</semester>
    <email>anish.kumar@student.edu</email>
  </student>
  <!-- ... one <student> element for every row of the students table ... -->
</students>"""

# Short explanation printed under each screenshot (keyed by file name).
SHOT_NOTES = {
    '01_login_page.png': 'index.php is the first page of the application. The user can log in with a username or an email address. A link leads to the registration page.',
    '02_login_invalid.png': 'When the password is wrong, password_verify() fails and a general message is shown, so an attacker cannot tell whether the username exists.',
    '03_register_validation.png': 'JavaScript checks every field before the form is sent: name pattern, username length, email format, minimum password length and matching passwords.',
    '04_register_success.png': 'After a successful registration the password is stored as a bcrypt hash and the user is redirected to the login page with a success message.',
    '05_dashboard.png': 'The dashboard shows total students, total courses, the current term, registered users, recently added students, students per semester and per course, and quick links to every module.',
    '06_add_student_form.png': 'The Add Student form contains Register Number, Student Name, Course, Semester, Email ID and Contact Number.',
    '07_add_student_validation.png': 'Submitting the form with empty fields shows an error message below each field. Nothing is sent to the server until the data is valid.',
    '08_add_student_duplicate.png': 'The server checks the database before inserting. Register number BCA23001 already exists, so the record is rejected with a clear message.',
    '09_add_student_filled.png': 'The form filled with valid details for the new student 20241BCA0215 - Anish Kumar (BCA, Semester 5).',
    '10_student_added.png': 'After saving, the user is taken to the student list with a success message. The new record appears in the table and students.xml is updated.',
    '11_search_students.png': 'Searching for "BCA23" uses a prepared statement with LIKE and shows only the matching register numbers.',
    '12_edit_student.png': 'The Edit Student page re-uses the same form, pre-filled with the existing data. Here the semester and contact number are being changed.',
    '13_edit_success.png': 'The UPDATE query succeeds, the XML file is refreshed and a success message is displayed.',
    '14_delete_confirm.png': 'Before deleting, a confirmation page shows the full record. The record is deleted only after the user clicks "Yes, Delete" (POST request with CSRF token).',
    '15_delete_success.png': 'The student is removed from MySQL and from students.xml, and a success message is shown.',
    '16_xml_view.png': 'The "Student Records - XML View" page reads students.xml with SimpleXML, compares it with MySQL ("In sync") and also shows the raw XML source.',
    '17_raw_xml.png': 'students.xml opened directly in the browser. It contains exactly the same records as the MySQL students table.',
    '18_mobile_dashboard.png': 'On a mobile phone the layout changes to a single column and the sidebar is hidden behind a menu button.',
    '19_mobile_menu.png': 'Tapping the menu button slides the sidebar in from the left.',
    '20_logout.png': 'Logout destroys the session and returns to the login page with a confirmation message.',
    '21_access_denied.png': 'Opening dashboard.php without logging in is blocked by require_login(); the visitor is redirected to the login page.',
}


def build_content():
    shots = json.load(open(os.path.join(SHOTS, 'shots.json'), encoding='utf-8'))
    B = []
    add = B.append

    # ------------------------------------------------------------------ front matter
    add(('front', 'DECLARATION'))
    add(('p', f'I, **{STUDENT}**, Register Number **{REGNO}**, a student of class **{CLASS}** (Bachelor of Computer Applications), '
              f'hereby declare that the mini project report entitled **"{TITLE}"** is a record of original work carried out by me '
              f'under the guidance of **{GUIDE}**.'))
    add(('p', 'I further declare that this project has been developed by me for the purpose of the mini project and that it has not been '
              'submitted, either in part or in full, for the award of any other degree, diploma or certificate.'))
    add(('sig', [('Place', ''), ('Date', '')], [STUDENT, REGNO]))

    add(('front', 'ACKNOWLEDGEMENT'))
    add(('p', f'I express my sincere gratitude to my project guide, **{GUIDE}**, for the valuable guidance, constant encouragement '
              'and helpful suggestions given throughout the development of this mini project. The feedback received at every stage '
              'helped me to improve both the application and this report.'))
    add(('p', 'I thank the faculty members of the department for providing the knowledge of web technologies and databases that '
              'formed the foundation of this work, and for the laboratory facilities made available to us.'))
    add(('p', 'I am also thankful to my parents, family and friends for their support, patience and motivation during the course of '
              'this project.'))
    add(('right', f'**{STUDENT}**\n{REGNO}'))

    add(('front', 'ABSTRACT'))
    add(('p', f'The **{TITLE}** ({SHORT}) is a web-based application that helps a university office store and manage the academic '
              'details of its students in one secure place. In many institutions student data is still maintained in registers or in '
              'separate spreadsheets, which makes searching slow, allows duplicate entries and offers no protection for personal information.'))
    add(('p', 'The proposed system provides secure login and registration for staff members, a dashboard that summarises the total '
              'number of students, courses and the running semester, and a complete student management module to add, view, search, '
              'edit and delete student records. Each record stores the register number, student name, course, semester, email ID and '
              'contact number. Every form is validated twice - instantly in the browser with JavaScript and again on the server with PHP - '
              'and duplicate register numbers are rejected.'))
    add(('p', 'The application is built only with **HTML, CSS, JavaScript, PHP, MySQL and XML** and runs on the XAMPP server without '
              'any framework. Data is stored in a MySQL database named `university_management`. After every change the records are also '
              'written to `students.xml`, which is displayed on a dedicated XML view page, demonstrating data exchange in XML format. '
              'Security is handled with password hashing, PHP sessions, prepared statements, output escaping and CSRF tokens. The user '
              'interface follows a clean navy, white and light-blue theme and is fully responsive on desktops, tablets and mobile phones.'))
    add(('p', '**Keywords:** Student Information System, PHP, MySQL, XML, XAMPP, CRUD, Web Application.'))

    add(('toc',))
    add(('lof',))
    add(('lot',))

    # ------------------------------------------------------------------ chapter 1
    add(('chapter', '1', 'INTRODUCTION'))
    add(('h2', '1.1 Overview of the Project'))
    add(('p', 'Every university has to maintain accurate information about its students: who they are, which course they belong to, '
              'which semester they are studying in and how they can be contacted. This information is used daily by the administrative '
              f'office, the examination section and the faculty. The {TITLE} ({SHORT}) is a web application that keeps all of this '
              'information in a central MySQL database and makes it available through a simple and attractive browser interface.'))
    add(('p', 'Authorised staff log in to the system, see a dashboard with important figures, and manage student records with add, view, '
              'search, edit and delete operations. The student data is also exported automatically to an XML file so that it can be '
              'shared with other applications.'))
    add(('h2', '1.2 Problem Statement'))
    add(('p', 'Maintaining student records manually or in spreadsheets causes several problems:'))
    add(('ul', ['Searching for one student among hundreds of records takes a long time.',
                'The same register number can be entered twice, which leads to inconsistent data.',
                'There is no validation, so wrong email IDs or phone numbers are stored easily.',
                'Files can be opened, copied or changed by anyone who has access to the computer.',
                'Summary information, such as the number of students in each semester, must be counted by hand.',
                'Sharing the data with another system requires manual copying.']))
    add(('p', 'A centralised, secure and easy-to-use web application is therefore required.'))
    add(('h2', '1.3 Objectives'))
    add(('ul', ['To provide secure login and registration for staff, with hashed passwords and sessions.',
                'To store student details (register number, name, course, semester, email ID and contact number) in a MySQL database.',
                'To implement complete CRUD operations - add, view, edit and delete - with search and filtering.',
                'To validate all inputs on both the client side and the server side and to prevent duplicate register numbers.',
                'To provide a dashboard showing total students, total courses, semester information and recently added students.',
                'To keep an XML copy of the student records synchronised with the database and display it on an XML view page.',
                'To design a clean, consistent and responsive user interface that works on any device.']))
    add(('h2', '1.4 Scope of the Project'))
    add(('p', 'The system is intended for the administrative staff of a university department. It covers user authentication, '
              'student record management, dashboard reporting and XML data export. It runs on a local XAMPP server and can be moved to '
              'any web server that supports PHP and MySQL. Modules such as attendance, marks, fees and student self-service login are '
              'outside the present scope and are listed as future enhancements.'))
    add(('h2', '1.5 Organisation of the Report'))
    add(('ul', ['**Chapter 2** analyses the existing system and describes the proposed system and its requirements.',
                '**Chapter 3** lists the hardware and software requirements and introduces the technologies used.',
                '**Chapter 4** presents the system design: architecture, modules, data flow diagrams, ER diagram, database, XML and folder structure.',
                '**Chapter 5** explains the implementation with important code segments.',
                '**Chapter 6** describes the testing carried out and the test cases.',
                '**Chapter 7** contains screenshots of the working application.',
                '**Chapter 8** gives the conclusion and future enhancements.',
                '**Appendix A** contains the complete source code of the project.']))

    # ------------------------------------------------------------------ chapter 2
    add(('chapter', '2', 'SYSTEM ANALYSIS'))
    add(('h2', '2.1 Existing System'))
    add(('p', 'In the existing system, student details are written in registers or typed into individual spreadsheet files maintained by '
              'different staff members. Its main limitations are:'))
    add(('ul', ['Time-consuming data entry and searching.',
                'No checking of duplicate or invalid data.',
                'No access control - anyone using the computer can read or change the files.',
                'Data is scattered across several files and is difficult to keep up to date.',
                'Reports and summaries have to be prepared manually.']))
    add(('h2', '2.2 Proposed System'))
    add(('p', f'The proposed system, {SHORT}, stores all student records in a single MySQL database and gives controlled access through '
              'a web browser. Its advantages are:'))
    add(('ul', ['Only registered and logged-in users can view or change data.',
                'Records can be found instantly by register number or name and filtered by course.',
                'Invalid data and duplicate register numbers are rejected automatically.',
                'The dashboard shows up-to-date statistics without any manual counting.',
                'Data is available in XML format for exchange with other applications.',
                'The application is free to run, as it uses only open-source software.']))
    add(('h2', '2.3 Feasibility Study'))
    add(('p', '**Technical feasibility:** The system uses HTML, CSS, JavaScript, PHP, MySQL and XML, which are mature and well-documented '
              'technologies. XAMPP installs Apache, PHP and MySQL in a few minutes on Windows, Linux or macOS. The project is therefore '
              'technically feasible.'))
    add(('p', '**Economic feasibility:** All the software used is open source and free of cost. The application runs on an ordinary '
              'computer, so no additional hardware has to be purchased.'))
    add(('p', '**Operational feasibility:** The interface uses familiar forms, tables and buttons, shows clear success and error messages '
              'and asks for confirmation before deleting. Staff with basic computer knowledge can use it without special training.'))
    add(('h2', '2.4 Functional Requirements'))
    add(('table', 'Functional requirements', ['ID', 'Requirement'], [
        ['FR1', 'The user shall be able to register with full name, username, email and password.'],
        ['FR2', 'The user shall be able to log in with a username or email and password, and log out.'],
        ['FR3', 'Pages other than login and registration shall be accessible only after login.'],
        ['FR4', 'The dashboard shall show total students, total courses, semester information, recently added students and quick actions.'],
        ['FR5', 'The user shall be able to add a student with register number, name, course, semester, email ID and contact number.'],
        ['FR6', 'The user shall be able to view all students and search by register number or name and filter by course.'],
        ['FR7', 'The user shall be able to edit and delete student records; deletion requires confirmation.'],
        ['FR8', 'The system shall reject duplicate register numbers and invalid input with clear messages.'],
        ['FR9', 'The system shall keep students.xml synchronised with the database and display it on the XML view page.'],
    ], [1, 7]))
    add(('h2', '2.5 Non-Functional Requirements'))
    add(('ul', ['**Security:** hashed passwords, session-based access control, prepared statements, output escaping and CSRF protection.',
                '**Usability:** consistent layout, clear navigation, helpful messages and confirmation before destructive actions.',
                '**Responsiveness:** the interface adapts to desktop, tablet and mobile screen sizes.',
                '**Performance:** pages load quickly; the database uses indexes on frequently searched columns.',
                '**Maintainability:** shared code is kept in reusable include files with meaningful comments.',
                '**Portability:** runs on any operating system that supports XAMPP and on any modern browser.']))

    # ------------------------------------------------------------------ chapter 3
    add(('chapter', '3', 'SYSTEM REQUIREMENTS'))
    add(('h2', '3.1 Hardware Requirements'))
    add(('table', 'Hardware requirements', ['Component', 'Minimum requirement'], [
        ['Processor', 'Intel Core i3 / AMD equivalent, 1 GHz or above'],
        ['RAM', '4 GB'],
        ['Hard disk', '500 MB of free space'],
        ['Display', '1366 x 768 resolution or above'],
        ['Input devices', 'Keyboard and mouse'],
    ], [2, 5]))
    add(('h2', '3.2 Software Requirements'))
    add(('table', 'Software requirements', ['Software', 'Specification'], [
        ['Operating system', 'Windows 10/11, Linux or macOS'],
        ['Web server package', 'XAMPP (Apache HTTP Server, PHP 8.x, MySQL / MariaDB, phpMyAdmin)'],
        ['Front end', 'HTML5, CSS3, JavaScript (ES5+)'],
        ['Back end', 'PHP 8.x with the MySQLi, DOM and SimpleXML extensions'],
        ['Database', 'MySQL / MariaDB'],
        ['Data exchange', 'XML'],
        ['Browser', 'Google Chrome, Microsoft Edge or Mozilla Firefox'],
        ['Code editor', 'Visual Studio Code (or any text editor)'],
    ], [2, 5]))
    add(('h2', '3.3 Technology Overview'))
    add(('p', '**HTML (HyperText Markup Language)** defines the structure of every page: forms, tables, buttons and navigation links. '
              'HTML5 input types such as `email` and `tel` give basic browser support for validation.'))
    add(('p', '**CSS (Cascading Style Sheets)** controls the appearance of the application. A single style sheet defines the colour '
              'theme, the sidebar and top bar layout, cards, tables and forms. Media queries make the design responsive.'))
    add(('p', '**JavaScript** runs in the browser. It validates forms before they are submitted, filters tables while the user types, '
              'shows and hides passwords, closes alert messages and opens the mobile menu.'))
    add(('p', '**PHP (Hypertext Preprocessor)** is the server-side language. It handles login and registration, sessions, validation, '
              'database queries through MySQLi prepared statements and the creation and reading of the XML file.'))
    add(('p', '**MySQL** is a relational database management system. The database `university_management` contains the tables '
              '`users` and `students`.'))
    add(('p', '**XML (eXtensible Markup Language)** is a text format for storing and exchanging structured data. The application writes '
              'the student records to `students.xml` with PHP DOMDocument and reads them back with SimpleXML.'))
    add(('p', '**XAMPP** is a free package containing Apache, MySQL/MariaDB, PHP and phpMyAdmin. It is used to run the project on a '
              'local computer.'))

    # ------------------------------------------------------------------ chapter 4
    add(('chapter', '4', 'SYSTEM DESIGN'))
    add(('h2', '4.1 System Architecture'))
    add(('p', 'The application follows a three-tier architecture. The browser (presentation tier) sends HTTP requests to Apache and PHP '
              '(application tier). PHP processes the request, reads or writes data in MySQL and the XML file (data tier), and returns '
              'an HTML page to the browser.'))
    add(('fig', os.path.join(DIAGRAMS, 'architecture.png'), 'Three-tier system architecture', 95))
    add(('h2', '4.2 Module Design'))
    add(('p', 'The system is divided into five modules, shown in Figure 4.2.'))
    add(('fig', os.path.join(DIAGRAMS, 'modules.png'), 'Module diagram', 80))
    add(('ol', ['**Authentication module** - login (index.php), registration (register.php) and logout (logout.php). Passwords are '
                'stored with `password_hash()` and checked with `password_verify()`; a PHP session remembers the logged-in user.',
                '**Dashboard module** - dashboard.php shows total students, total courses, the current academic term, registered users, '
                'the five most recently added students, the number of students in each semester and course, and quick action buttons.',
                '**Student management module** - add_student.php, view_students.php, edit_student.php and delete_student.php implement '
                'the CRUD operations with search, validation, duplicate checking and delete confirmation.',
                '**Database module** - db.php connects to MySQL; the SQL script creates the `users` and `students` tables with primary '
                'and unique keys. All queries use prepared statements.',
                '**XML module** - `sync_students_xml()` regenerates students.xml after every change, and xml_view.php displays it as '
                '"Student Records - XML View".']))
    add(('h2', '4.3 Data Flow Diagrams'))
    add(('p', 'The context diagram (Level 0) shows the whole system as a single process that exchanges data with the staff user and '
              'the three data stores.'))
    add(('fig', os.path.join(DIAGRAMS, 'dfd0.png'), 'Data flow diagram - Level 0 (context diagram)', 80))
    add(('p', 'The Level 1 diagram breaks the system into its main processes: login/registration, dashboard, search, student '
              'management and XML synchronisation.'))
    add(('fig', os.path.join(DIAGRAMS, 'dfd1.png'), 'Data flow diagram - Level 1', 125))
    add(('h2', '4.4 Entity Relationship Diagram'))
    add(('p', 'The system has two entities. A staff user (USERS) manages many student records (STUDENTS). The tables are independent '
              'in the database because any logged-in staff member may manage any student.'))
    add(('fig', os.path.join(DIAGRAMS, 'er.png'), 'Entity relationship diagram', 85))
    add(('h2', '4.5 Database Design'))
    add(('p', 'Database name: **university_management** (character set utf8mb4). The structure of the two tables is given below.'))
    add(('table', 'Table structure - users', ['Column', 'Data type', 'Constraints', 'Description'], [
        ['id', 'INT UNSIGNED', 'PRIMARY KEY, AUTO_INCREMENT', 'Unique user ID'],
        ['full_name', 'VARCHAR(100)', 'NOT NULL', 'Name of the staff member'],
        ['username', 'VARCHAR(30)', 'NOT NULL, UNIQUE', 'Login name'],
        ['email', 'VARCHAR(100)', 'NOT NULL, UNIQUE', 'Email address (can also be used to log in)'],
        ['password', 'VARCHAR(255)', 'NOT NULL', 'bcrypt hash from password_hash()'],
        ['created_at', 'TIMESTAMP', 'DEFAULT CURRENT_TIMESTAMP', 'Date of registration'],
    ], [2, 2, 3, 3.4]))
    add(('table', 'Table structure - students', ['Column', 'Data type', 'Constraints', 'Description'], [
        ['id', 'INT UNSIGNED', 'PRIMARY KEY, AUTO_INCREMENT', 'Unique record ID'],
        ['register_number', 'VARCHAR(20)', 'NOT NULL, UNIQUE', 'University register number'],
        ['student_name', 'VARCHAR(100)', 'NOT NULL, INDEX', 'Full name of the student'],
        ['course', 'VARCHAR(50)', 'NOT NULL, INDEX', 'Course (BCA, BBA, B.Com, ...)'],
        ['semester', 'TINYINT UNSIGNED', 'NOT NULL (1 - 8)', 'Current semester'],
        ['email', 'VARCHAR(100)', 'NOT NULL', 'Email ID of the student'],
        ['contact_number', 'VARCHAR(10)', 'NOT NULL', '10-digit mobile number'],
        ['created_at', 'TIMESTAMP', 'DEFAULT CURRENT_TIMESTAMP', 'Date the record was added'],
        ['updated_at', 'TIMESTAMP', 'ON UPDATE CURRENT_TIMESTAMP', 'Date of the last change'],
    ], [2.2, 2, 3, 3.2]))
    add(('h2', '4.6 XML Design'))
    add(('p', 'The XML file has a root element `<students>` with the attributes `generated` (date and time) and `total` (number of '
              'records). Each student is a `<student>` element with its database ID as an attribute and one child element per field.'))
    add(('code', 'xml', XML_STRUCTURE, {'title': 'Structure of students.xml'}))
    add(('h2', '4.7 Folder Structure'))
    add(('p', 'The project is placed in the `htdocs` folder of XAMPP. Reusable PHP parts are kept in `includes/`, style sheets and '
              'scripts in `assets/`, and the SQL script in `database/`.'))
    add(('code', 'text', FOLDER_TREE, {'title': 'Project folder structure'}))
    add(('h2', '4.8 User Interface Design'))
    add(('p', 'All inner pages share the same layout: a navy sidebar with the main menu on the left, a white top bar with the page title, '
              'current date, user name and logout button, and the page content on a light background. Information is grouped in '
              'white cards. Success messages are green, errors red and warnings amber. Below 992 pixels the sidebar becomes a slide-in '
              'menu and forms change to a single column. Screenshots of every screen are given in Chapter 7.'))

    # ------------------------------------------------------------------ chapter 5
    add(('chapter', '5', 'IMPLEMENTATION'))
    add(('p', 'This chapter explains how the important features were implemented. The complete source code is given in Appendix A.'))
    add(('h2', '5.1 Database Connectivity'))
    add(('p', 'Every page includes `db.php` first. It connects to MySQL with the MySQLi extension and configures it to throw exceptions, '
              'so that errors are never silently ignored. If the connection fails, a friendly help message is shown.'))
    add(snippet('db.php', 'php', "define('DB_HOST'", "$conn->set_charset('utf8mb4');"))
    add(('h2', '5.2 Authentication and Sessions'))
    add(('p', 'During registration the password is converted into a secure bcrypt hash with `password_hash()`; the plain password is '
              'never stored.'))
    add(snippet('register.php', 'php', '$hash = password_hash(', '$stmt->close();'))
    add(('p', 'At login the user is fetched with a prepared statement and the password is checked with `password_verify()`. '
              'On success the session ID is regenerated (to prevent session fixation) and the user details are stored in `$_SESSION`.'))
    add(snippet('index.php', 'php', "$stmt = $conn->prepare('SELECT id, full_name", "redirect('dashboard.php');", 1))
    add(('p', 'Every protected page calls `require_login()` at the top. Visitors without a valid session are redirected to the login page.'))
    add(snippet('includes/functions.php', 'php', 'function require_login()', '^}'))
    add(('h2', '5.3 CRUD Operations'))
    add(('p', '**Create:** add_student.php validates the input, checks that the register number is not already used and inserts the '
              'record with a prepared statement. The XML file is then regenerated.'))
    add(snippet('add_student.php', 'php', "$stmt = $conn->prepare('INSERT INTO students", 'if (sync_students_xml($conn)) {'))
    add(('p', '**Read and search:** view_students.php builds the WHERE clause from the search box and the course filter. The search '
              'text is bound as a parameter, so SQL injection is not possible.'))
    add(snippet('view_students.php', 'php', "if ($search !== '') {", '$students = $stmt->get_result()'))
    add(('p', '**Update:** edit_student.php re-uses the same form and validation. The duplicate check ignores the student being edited.'))
    add(snippet('edit_student.php', 'php', "$stmt = $conn->prepare('UPDATE students", '$stmt->close();'))
    add(('p', '**Delete:** delete_student.php first shows a confirmation page (GET). The record is deleted only when the confirmation '
              'form is submitted (POST) with a valid CSRF token.'))
    add(snippet('delete_student.php', 'php', "$stmt = $conn->prepare('DELETE FROM students", "redirect('view_students.php');"))
    add(('h2', '5.4 XML Synchronisation'))
    add(('p', 'The function `sync_students_xml()` reads all students from MySQL and builds a new XML document with DOMDocument, '
              'which automatically escapes special characters. It is called after every insert, update and delete, so the XML file '
              'always matches the database.'))
    add(snippet('includes/functions.php', 'php', 'function sync_students_xml($conn)', '^}'))
    add(('p', 'xml_view.php reads the file with `simplexml_load_file()`, lists the records in a table and compares the record count '
              'with MySQL to show whether the two are in sync. A "Sync Now" button can rebuild the file manually.'))
    add(('h2', '5.5 Input Validation'))
    add(('p', 'Validation is performed twice. JavaScript (`script.js`) gives instant feedback in the browser, and PHP '
              '(`validate_student()`) repeats every check on the server, because browser checks can be bypassed.'))
    add(('table', 'Validation rules for the student form', ['Field', 'Rule', 'Error message'], [
        ['Register Number', 'Required, 5-20 letters/digits, unique', 'Use 5-20 letters and digits only / already exists'],
        ['Student Name', 'Required, 3-100 letters, spaces, dots', 'Name must be 3-100 characters'],
        ['Course', 'Must be one of the listed courses', 'Please select a valid course'],
        ['Semester', 'Number between 1 and 8', 'Please select a semester between 1 and 8'],
        ['Email ID', 'Required, valid email format', 'Please enter a valid email address'],
        ['Contact Number', 'Required, 10 digits starting with 6-9', 'Enter a valid 10-digit mobile number'],
    ], [2, 3, 3.5]))
    add(snippet('includes/functions.php', 'php', 'function validate_student(array $data)', '^}'))
    add(('h2', '5.6 Security Measures'))
    add(('table', 'Security measures', ['Threat', 'Measure used in the project'], [
        ['SQL injection', 'All queries with user input use MySQLi prepared statements with bound parameters.'],
        ['Cross-site scripting (XSS)', 'All output is escaped with htmlspecialchars() through the helper function e().'],
        ['Cross-site request forgery (CSRF)', 'Every form contains a random token stored in the session and verified on submit.'],
        ['Password theft', 'Passwords are stored as bcrypt hashes using password_hash() / password_verify().'],
        ['Session fixation', 'session_regenerate_id(true) is called after a successful login.'],
        ['Unauthorised access', 'require_login() protects every inner page; includes/ and database/ are blocked by .htaccess.'],
        ['Accidental deletion', 'A confirmation page is shown and deletion is allowed only through a POST request.'],
    ], [2.2, 5]))
    add(('h2', '5.7 Running the Project on XAMPP'))
    add(('ol', ['Install XAMPP and start **Apache** and **MySQL** from the XAMPP Control Panel.',
                'Copy the `university_management` folder into `C:\\xampp\\htdocs\\` (or `/opt/lampp/htdocs/` on Linux).',
                'Open `http://localhost/phpmyadmin`, choose **Import** and import `database/university_management.sql`.',
                'Open `http://localhost/university_management/` in the browser.',
                'Log in with the sample account **admin / Admin@123**, or register a new account.']))

    # ------------------------------------------------------------------ chapter 6
    add(('chapter', '6', 'TESTING'))
    add(('h2', '6.1 Testing Methods'))
    add(('p', '**Unit testing:** each PHP helper function (validation, duplicate check, XML synchronisation) and each JavaScript '
              'validation rule was tested separately with valid and invalid values.'))
    add(('p', '**Integration testing:** the pages were tested together with the database and the XML file, for example checking that '
              'adding a student updates both the table and students.xml.'))
    add(('p', '**System testing:** the complete application was tested from login to logout in the browser, on desktop and mobile '
              'screen sizes.'))
    add(('p', '**Black-box testing:** test cases were designed from the requirements, without looking at the code, by giving inputs '
              'and comparing the actual output with the expected output.'))
    add(('h2', '6.2 Test Cases'))
    add(('table', 'Test cases', ['ID', 'Test description', 'Input', 'Expected output', 'Result'], [
        ['TC01', 'Open a protected page without login', 'dashboard.php', 'Redirected to login page with message (Fig. 7.21)', 'Pass'],
        ['TC02', 'Login with wrong password', 'admin / wrong password', '"Invalid username or password." (Fig. 7.2)', 'Pass'],
        ['TC03', 'Login with valid details', 'anish_kumar / Anish@2024', 'Dashboard opens with welcome message (Fig. 7.5)', 'Pass'],
        ['TC04', 'Registration validation', 'Short name, invalid email, short password', 'Error under each invalid field (Fig. 7.3)', 'Pass'],
        ['TC05', 'Registration with existing username', 'admin', '"This username is already taken."', 'Pass'],
        ['TC06', 'Successful registration', 'Valid new user details', 'Redirected to login with success message (Fig. 7.4)', 'Pass'],
        ['TC07', 'Add student with empty fields', 'All fields empty', 'Required-field errors; nothing saved (Fig. 7.7)', 'Pass'],
        ['TC08', 'Add student with invalid phone', '12345', '"Enter a valid 10-digit mobile number..."', 'Pass'],
        ['TC09', 'Add student with duplicate register number', 'BCA23001', '"A student with this register number already exists." (Fig. 7.8)', 'Pass'],
        ['TC10', 'Add valid student', '20241BCA0215, Anish Kumar, BCA, Sem 5', 'Saved, listed and XML updated (Fig. 7.10)', 'Pass'],
        ['TC11', 'Search students', 'BCA23', 'Only matching records shown (Fig. 7.11)', 'Pass'],
        ['TC12', 'Edit student', 'Semester 3 to 4, new phone', 'Record and XML updated (Fig. 7.13)', 'Pass'],
        ['TC13', 'Delete student', 'Confirm delete', 'Record removed from MySQL and XML (Fig. 7.15)', 'Pass'],
        ['TC14', 'XML synchronisation', 'Open XML Records', 'Same data as MySQL, status "In sync" (Fig. 7.16)', 'Pass'],
        ['TC15', 'SQL injection attempt', "' OR 1=1 --", '"No students match your search."', 'Pass'],
        ['TC16', 'XSS attempt', '<script>alert(1)</script> as name', 'Rejected by validation; output escaped', 'Pass'],
        ['TC17', 'Responsive layout', 'Mobile screen (390 px)', 'Single column, slide-in menu (Fig. 7.18, 7.19)', 'Pass'],
        ['TC18', 'Logout', 'Click Logout', 'Session destroyed, login page shown (Fig. 7.20)', 'Pass'],
    ], [1.1, 3, 2.8, 3.6, 1.1]))

    # ------------------------------------------------------------------ chapter 7
    add(('chapter', '7', 'SCREENSHOTS'))
    add(('p', 'The following screenshots were taken from the running application. They show every module, including validation '
              'messages, the XML view and the mobile layout.'))
    for s in shots:
        title = s['title'].replace('\u2013', '-')
        mobile = s['file'].startswith(('18_', '19_'))
        add(('fig', os.path.join(SHOTS, s['file']), title, 150 if mobile else 160, SHOT_NOTES.get(s['file'], '')))

    # ------------------------------------------------------------------ chapter 8
    add(('chapter', '8', 'CONCLUSION AND FUTURE ENHANCEMENTS'))
    add(('h2', '8.1 Conclusion'))
    add(('p', f'The {TITLE} has been developed successfully using HTML, CSS, JavaScript, PHP, MySQL and XML, and it runs on the '
              'XAMPP server. All the planned modules - login and registration, dashboard, student management with search, the database '
              'and the XML view - are complete and working.'))
    add(('p', 'The system replaces slow and error-prone manual record keeping with a secure, centralised and easy-to-use web '
              'application. Validation on both the client and the server keeps the data accurate, prepared statements, hashing and CSRF '
              'tokens keep it secure, and the automatic XML file makes the data easy to share. Working on this project gave practical '
              'experience in web design, server-side programming, database design and web security.'))
    add(('h2', '8.2 Future Enhancements'))
    add(('ul', ['Role-based access for administrators, faculty and students.',
                'Attendance, internal marks and examination result modules.',
                'Export of student lists to PDF and Excel.',
                'Upload of student profile photographs and documents.',
                'Email and SMS notifications to students.',
                'Pagination and advanced filters for very large numbers of records.',
                'Password reset through email.']))

    # ------------------------------------------------------------------ references
    add(('chapter', None, 'REFERENCES'))
    add(('ol', ['PHP Manual - The PHP Group. https://www.php.net/manual/',
                'MySQL 8.0 Reference Manual - Oracle Corporation. https://dev.mysql.com/doc/',
                'MDN Web Docs: HTML, CSS and JavaScript - Mozilla. https://developer.mozilla.org/',
                'Extensible Markup Language (XML) 1.0 - W3C Recommendation. https://www.w3.org/TR/xml/',
                'XAMPP Apache + MariaDB + PHP + Perl - Apache Friends. https://www.apachefriends.org/',
                'OWASP Cheat Sheet Series (SQL Injection, XSS and CSRF prevention). https://cheatsheetseries.owasp.org/',
                'Robin Nixon, "Learning PHP, MySQL & JavaScript", O\'Reilly Media.']))

    # ------------------------------------------------------------------ appendix
    add(('chapter', 'A', 'SOURCE CODE', 'APPENDIX'))
    add(('p', 'This appendix contains the complete source code of the project, file by file, exactly as submitted in the '
              '`university_management` folder.'))
    for i, (rel, desc) in enumerate(SOURCE_FILES, 1):
        ext = '.htaccess' if rel.endswith('.htaccess') else os.path.splitext(rel)[1]
        add(('h2', f'A.{i} {rel}'))
        add(('p', desc))
        add(('code', LANG[ext], read(rel), {'listing': True, 'start': 1}))
    return B
