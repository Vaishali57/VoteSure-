-- DUMP OF aadhar.db --
BEGIN TRANSACTION;
CREATE TABLE aadhar_numbers (
                aadhar_number TEXT PRIMARY KEY
            );
INSERT INTO "aadhar_numbers" VALUES('1234 5678 9012');
INSERT INTO "aadhar_numbers" VALUES('2345 6789 0123');
INSERT INTO "aadhar_numbers" VALUES('3456 7890 1234');
INSERT INTO "aadhar_numbers" VALUES('4567 8901 2345');
INSERT INTO "aadhar_numbers" VALUES('5678 9012 3456');
INSERT INTO "aadhar_numbers" VALUES('6789 0123 4567');
INSERT INTO "aadhar_numbers" VALUES('7890 1234 5678');
INSERT INTO "aadhar_numbers" VALUES('8901 2345 6789');
INSERT INTO "aadhar_numbers" VALUES('9012 3456 7890');
INSERT INTO "aadhar_numbers" VALUES('0123 4567 8901');
INSERT INTO "aadhar_numbers" VALUES('1111 2222 3333');
INSERT INTO "aadhar_numbers" VALUES('4444 5555 6666');
INSERT INTO "aadhar_numbers" VALUES('7777 8888 9999');
INSERT INTO "aadhar_numbers" VALUES('1212 3434 5656');
INSERT INTO "aadhar_numbers" VALUES('8989 0101 2323');
INSERT INTO "aadhar_numbers" VALUES('4545 6767 8989');
INSERT INTO "aadhar_numbers" VALUES('9876 5432 1098');
INSERT INTO "aadhar_numbers" VALUES('8765 4321 0987');
INSERT INTO "aadhar_numbers" VALUES('7654 3210 9876');
INSERT INTO "aadhar_numbers" VALUES('6543 2109 8765');
COMMIT;


-- DUMP OF users.db --
BEGIN TRANSACTION;
CREATE TABLE candidates (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            symbol TEXT NOT NULL,
            label TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        , constituency TEXT DEFAULT 'General', area TEXT DEFAULT 'General', ward TEXT DEFAULT 'General', photo TEXT DEFAULT 'images/candidates/m1.png');
INSERT INTO "candidates" VALUES('K1_M','Bopanna CM','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Kodagu','Madikeri','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('K2_M','Muthappa K','images/congress_logo.png','Congress','2026-04-27 07:20:18','Kodagu','Madikeri','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('K3_M','Appachu Ranjan','images/jds_logo.png','JDS','2026-04-27 07:20:18','Kodagu','Madikeri','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('K1_V','Ponnanna AS','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Kodagu','Virajpet','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('K2_V','Biddappa N','images/congress_logo.png','Congress','2026-04-27 07:20:18','Kodagu','Virajpet','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('K3_V','Kushalappa Gowda','images/jds_logo.png','JDS','2026-04-27 07:20:18','Kodagu','Virajpet','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('K1_S','Subbaiah KV','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Kodagu','Somwarpet','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('K2_S','Naveen Machaiah','images/congress_logo.png','Congress','2026-04-27 07:20:18','Kodagu','Somwarpet','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('K3_S','Someshwar Rao','images/jds_logo.png','JDS','2026-04-27 07:20:18','Kodagu','Somwarpet','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('B1_J','Ananth Kumar D','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Bangalore','Jayanagar','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('B2_J','Ramalinga Reddy','images/congress_logo.png','Congress','2026-04-27 07:20:18','Bangalore','Jayanagar','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('B3_J','Siddaraju M','images/jds_logo.png','JDS','2026-04-27 07:20:18','Bangalore','Jayanagar','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('B1_I','Priya Krishna','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Bangalore','Indiranagar','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('B2_I','Krishna Byre Gowda','images/congress_logo.png','Congress','2026-04-27 07:20:18','Bangalore','Indiranagar','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('B3_I','Narayana Swamy','images/jds_logo.png','JDS','2026-04-27 07:20:18','Bangalore','Indiranagar','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('B1_W','Vishwanath C','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Bangalore','Whitefield','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('B2_W','Roshan Baig','images/congress_logo.png','Congress','2026-04-27 07:20:18','Bangalore','Whitefield','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('B3_W','Devane Gowda','images/jds_logo.png','JDS','2026-04-27 07:20:18','Bangalore','Whitefield','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('U1_H','Pralhad Joshi','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Uttara Karnataka','Hubli','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('U2_H','DK Shivakumar','images/congress_logo.png','Congress','2026-04-27 07:20:18','Uttara Karnataka','Hubli','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('U3_H','Basavaraj Bommai','images/jds_logo.png','JDS','2026-04-27 07:20:18','Uttara Karnataka','Hubli','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('U1_D','Aravind Bellad','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Uttara Karnataka','Dharwad','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('U2_D','Vinay Kulkarni','images/congress_logo.png','Congress','2026-04-27 07:20:18','Uttara Karnataka','Dharwad','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('U3_D','Kishore Kumar','images/jds_logo.png','JDS','2026-04-27 07:20:18','Uttara Karnataka','Dharwad','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('U1_B','Abhay Patil','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Uttara Karnataka','Belagavi','General','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('U2_B','Satish Jarkiholi','images/congress_logo.png','Congress','2026-04-27 07:20:18','Uttara Karnataka','Belagavi','General','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('U3_B','Balachandra Rao','images/jds_logo.png','JDS','2026-04-27 07:20:18','Uttara Karnataka','Belagavi','General','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M1_S_1','Rajesh Shetty','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 1','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('M2_S_1','Krishna Palemar','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 1','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M3_S_1','Kavitha Sanil','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 1','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M1_S_2','Praveen Chandra','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 2','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M2_S_2','UT Khader','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 2','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M3_S_2','Ivan D''Souza','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 2','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('M1_S_3','Vedavyas Kamath','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 3','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M2_S_3','Ramanath Rai','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 3','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('M3_S_3','BA Mohiuddin','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Surathkal','Ward 3','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M1_U_1','Yogish Bhat','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Ullal','Ward 1','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('M2_U_1','Abhayachandra Jain','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Ullal','Ward 1','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M3_U_1','Vasanth Bangera','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Ullal','Ward 1','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M1_U_2','Nalin Kumar','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Ullal','Ward 2','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M2_U_2','Mithun Rai','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Ullal','Ward 2','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('M3_U_2','Pushparaj Jain','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Ullal','Ward 2','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M1_U_3','Angara S','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Ullal','Ward 3','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M2_U_3','Shakuntala Shetty','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Ullal','Ward 3','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M3_U_3','Prabodh Rao','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Ullal','Ward 3','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('M1_M_1','Harish Kumar','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 1','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M2_M_1','Umanath Kotian','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 1','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('M3_M_1','Ashwin Pereira','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 1','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M1_M_2','Sanjeeva Matandoor','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 2','images/candidates/m1.png');
INSERT INTO "candidates" VALUES('M2_M_2','Sudhakar Shetty','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 2','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M3_M_2','Vasant poojary','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 2','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M1_M_3','Bantwal Nayak','images/bjp_logo.png','BJP','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 3','images/candidates/m2.png');
INSERT INTO "candidates" VALUES('M2_M_3','Janardhan Poojary','images/congress_logo.png','Congress','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 3','images/candidates/m3.png');
INSERT INTO "candidates" VALUES('M3_M_3','Bhaskar Moily','images/jds_logo.png','JDS','2026-04-27 07:20:18','Mangalore','Moodabidri','Ward 3','images/candidates/m1.png');
CREATE TABLE users (
            id TEXT PRIMARY KEY,
            password TEXT,
            role TEXT,
            voted INTEGER,
            name TEXT,
            email TEXT,
            phone TEXT,
            voter_id TEXT
        , face_image TEXT, firebase_uid TEXT, face_verified INTEGER DEFAULT 0, voted_time TEXT, voted_location TEXT, profile_image TEXT);
INSERT INTO "users" VALUES('admin@votesure.com','admin123','admin',0,'System Admin','admin@votesure.com','0000000000','ADMIN000',NULL,NULL,0,NULL,NULL,NULL);
CREATE TABLE votes (
            candidate TEXT
        );
COMMIT;
