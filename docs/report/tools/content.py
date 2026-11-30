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


LOGIN_CODE = """$stmt = $conn->prepare('SELECT id, full_name, username, password FROM users WHERE username = ? OR email = ? LIMIT 1');
$stmt->bind_param('ss', $username, $username);
$stmt->execute();
$user = $stmt->get_result()->fetch_assoc();

if ($user && password_verify($password, $user['password'])) {
    session_regenerate_id(true);              // prevents session fixation
    $_SESSION['user_id']   = (int) $user['id'];
    $_SESSION['full_name'] = $user['full_name'];
    redirect('dashboard.php');
} else {
    $error = 'Invalid username or password.';
}"""

SHORT_SHOTS = ['01_login_page.png', '03_register_validation.png', '05_dashboard.png', '08_add_student_duplicate.png',
               '10_student_added.png', '12_edit_student.png', '14_delete_confirm.png', '16_xml_view.png']


def build_content():
    shots = {s['file']: s['title'] for s in json.load(open(os.path.join(SHOTS, 'shots.json'), encoding='utf-8'))}
    B = []
    add = B.append

    # ------------------------------------------------------------------ front matter
    add(('front', 'DECLARATION'))
    add(('p', f'I, **{STUDENT}**, Register Number **{REGNO}**, of class **{CLASS}**, hereby declare that the mini project '
              f'report entitled **"{TITLE}"** is a record of original work done by me under the guidance of **{GUIDE}**, '
              'and that it has not been submitted elsewhere for the award of any degree or diploma.'))
    add(('sig', [('Place', ''), ('Date', '')], [STUDENT, REGNO]))
    add(('p', ''))
    add(('h2', 'ACKNOWLEDGEMENT'))
    add(('p', f'I sincerely thank my guide, **{GUIDE}**, for the guidance and encouragement given throughout this mini project. '
              'I also thank the faculty of the department for their support, and my family and friends for their motivation.'))

    add(('front', 'ABSTRACT'))
    add(('p', f'The **{TITLE}** ({SHORT}) is a web application that lets university staff store and manage student records '
              'in one secure place, replacing slow and error-prone registers and spreadsheets.'))
    add(('p', 'Staff can register, log in and see a dashboard with total students, courses and semester information. They can '
              'add, view, search, edit and delete student records (register number, name, course, semester, email ID and contact '
              'number). Inputs are validated with JavaScript and PHP, and duplicate register numbers are rejected. After every '
              'change the records are also written to `students.xml`, which is shown on an XML view page.'))
    add(('p', 'The system is built with **HTML, CSS, JavaScript, PHP, MySQL and XML** on XAMPP, without any framework. It uses '
              'password hashing, sessions, prepared statements, output escaping and CSRF tokens for security, and has a '
              'responsive navy, white and light-blue interface.'))
    add(('toc',))

    # ------------------------------------------------------------------ 1
    add(('chapter', '1', 'INTRODUCTION'))
    add(('h2', '1.1 Problem Statement'))
    add(('p', 'Student details kept in registers or spreadsheets are slow to search, allow duplicate and invalid entries, have no '
              'access control and need manual counting for summaries.'))
    add(('h2', '1.2 Objectives'))
    add(('ul', ['Secure login and registration with hashed passwords and sessions.',
                'Add, view, search, edit and delete student records stored in MySQL.',
                'Client-side and server-side validation; no duplicate register numbers.',
                'A dashboard with total students, total courses and semester information.',
                'An XML copy of the records, kept in sync with the database.',
                'A clean, responsive user interface.']))
    add(('h2', '1.3 Requirements'))
    add(('table', 'Hardware and software requirements', ['Item', 'Requirement'], [
        ['Hardware', 'PC with 1 GHz processor, 4 GB RAM, 500 MB free disk space'],
        ['Operating system', 'Windows, Linux or macOS'],
        ['Server package', 'XAMPP (Apache, PHP 8.x, MySQL / MariaDB, phpMyAdmin)'],
        ['Technologies', 'HTML, CSS, JavaScript, PHP (MySQLi), MySQL, XML'],
        ['Browser', 'Chrome, Edge or Firefox'],
    ], [2, 5]))

    # ------------------------------------------------------------------ 2
    add(('chapter', '2', 'SYSTEM DESIGN'))
    add(('h2', '2.1 Architecture and Modules'))
    add(('p', 'The browser sends requests to Apache/PHP, which reads and writes the MySQL database and the XML file and returns '
              'HTML pages. The system has five modules: **Authentication** (login, registration, logout), **Dashboard**, '
              '**Student Management** (add, view/search, edit, delete), **Database** and **XML**.'))
    add(('fig', os.path.join(DIAGRAMS, 'architecture.png'), 'System architecture', 70))
    add(('h2', '2.2 Database Design'))
    add(('p', 'Database **university_management** has two tables: `users` (id, full_name, username, email, password, created_at) '
              'and `students` (id, register_number, student_name, course, semester, email, contact_number, created_at, '
              'updated_at). `username`, `email` and `register_number` are unique keys.'))
    add(('fig', os.path.join(DIAGRAMS, 'er.png'), 'Entity relationship diagram', 55))

    # ------------------------------------------------------------------ 3
    add(('chapter', '3', 'IMPLEMENTATION'))
    add(('p', '**Login:** the password is checked with `password_verify()` against the stored hash, and the session ID is '
              'regenerated after a successful login.'))
    add(('code', 'php', LOGIN_CODE, {'title': 'index.php (login check, simplified)'}))
    add(('p', '**Add student:** after validation and the duplicate check, the record is inserted with a prepared statement '
              '(safe from SQL injection).'))
    add(snippet('add_student.php', 'php', "$stmt = $conn->prepare('INSERT INTO students", '$stmt->close();'))
    add(('p', '**XML sync:** after every add, edit or delete, `sync_students_xml()` rebuilds `students.xml` from MySQL using '
              'DOMDocument.'))
    add(snippet('includes/functions.php', 'php', "while ($row = $result->fetch_assoc()) {", '$root->appendChild($student);'))

    # ------------------------------------------------------------------ 4
    add(('chapter', '4', 'SCREENSHOTS'))
    for f in SHORT_SHOTS:
        add(('fig', os.path.join(SHOTS, f), shots[f].replace('\u2013', '-'), 100))

    # ------------------------------------------------------------------ 5
    add(('chapter', '5', 'TESTING AND CONCLUSION'))
    add(('h2', '5.1 Test Cases'))
    add(('table', 'Test cases', ['ID', 'Test', 'Expected result', 'Result'], [
        ['TC01', 'Login with wrong password', '"Invalid username or password."', 'Pass'],
        ['TC02', 'Login with valid details', 'Dashboard opens', 'Pass'],
        ['TC03', 'Open dashboard without login', 'Redirected to login page', 'Pass'],
        ['TC04', 'Add student with empty / invalid fields', 'Error shown under each field', 'Pass'],
        ['TC05', 'Add duplicate register number (BCA23001)', '"Register number already exists."', 'Pass'],
        ['TC06', 'Add valid student (20241BCA0215)', 'Saved, listed and XML updated', 'Pass'],
        ['TC07', 'Search "BCA23"', 'Only matching records shown', 'Pass'],
        ['TC08', 'Edit and delete a student', 'Changes saved in MySQL and XML', 'Pass'],
        ['TC09', "SQL injection: ' OR 1=1 --", 'No records returned', 'Pass'],
        ['TC10', 'Logout', 'Session destroyed', 'Pass'],
    ], [1, 3.6, 3.4, 1]))
    add(('h2', '5.2 Conclusion'))
    add(('p', f'{SHORT} was developed successfully with HTML, CSS, JavaScript, PHP, MySQL and XML and runs on XAMPP. All modules '
              '- login, dashboard, student management, database and XML view - work as planned, giving a secure and easy way to '
              'manage student records. Future enhancements include role-based access, attendance and marks modules, '
              'PDF/Excel export and email notifications.'))
    add(('h2', '5.3 References'))
    add(('ol', ['PHP Manual - https://www.php.net/manual/',
                'MySQL Reference Manual - https://dev.mysql.com/doc/',
                'MDN Web Docs - https://developer.mozilla.org/',
                'W3C XML 1.0 - https://www.w3.org/TR/xml/']))
    return B
