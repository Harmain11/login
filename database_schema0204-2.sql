-- Updated Categories Table (No Changes)
CREATE TABLE Categories (
    CategoryID INT AUTO_INCREMENT PRIMARY KEY,
    CategoryName VARCHAR(255),
    ParentCategoryID INT NULL,
    FOREIGN KEY (ParentCategoryID) REFERENCES Categories(CategoryID)
);

-- Updated Locations Table (No Changes)
CREATE TABLE Locations (
    LocationID INT AUTO_INCREMENT PRIMARY KEY,
    BusinessID INT,
    LocationName VARCHAR(255),
    Address VARCHAR(255),
    City VARCHAR(100),
    State VARCHAR(50),
    ZipCode VARCHAR(20),
    Latitude DECIMAL(9,6),
    Longitude DECIMAL(9,6),
    PhoneNumber VARCHAR(20) NULL,  -- Unique phone number for location
    FOREIGN KEY (BusinessID) REFERENCES Businesses(BusinessID)
);

-- Updated Businesses Table
CREATE TABLE Businesses (
    BusinessID INT AUTO_INCREMENT PRIMARY KEY,
    BusinessName VARCHAR(255),
    Industry VARCHAR(255),
    BusinessType VARCHAR(255),
    Description TEXT,
    PhoneNumber VARCHAR(20),
    Email VARCHAR(255),
    Website VARCHAR(255),
    Instagram VARCHAR(255) NULL,  -- Dedicated column for Instagram handle
    SocialMediaLinks TEXT,
    DateJoined DATE,
    ServiceArea TEXT NULL  -- NEW: Service areas covered by the business
);

-- Updated Ads Table
CREATE TABLE Ads (
    AdID INT AUTO_INCREMENT PRIMARY KEY,
    UploaderID INT,  -- Tracks who uploaded the ad
    LastEditorID INT,  -- Tracks who last edited the ad
    BusinessID INT NULL,
    IndividualID INT NULL,
    OwnerName VARCHAR(255) NULL,  -- NEW: Name associated with the ad for individuals
    AdTitle VARCHAR(255),
    AdDescription TEXT,
    AdType ENUM('Classified Ad', 'Business Advertisement', 'Sale Advertisement', 'Event Advertisement', 'Vehicle Advertisement'),
    Industry VARCHAR(255) NULL,  -- Industry classification
    CategoryID INT,
    SubCategoryID INT NULL,
    SubSubCategoryID INT NULL,  -- Sub-subcategory field
    Classification ENUM('Product', 'Service') NULL,  -- Product or Service classification
    Keywords TEXT,
    Price VARCHAR(50) NULL,  -- Stores price information
    Bedrooms INT NULL,  -- NEW: Number of bedrooms for property ads
    Bathrooms INT NULL,  -- NEW: Number of bathrooms for property ads
    SquareFootage VARCHAR(50) NULL,  -- NEW: Property size
    PostDate DATE,
    StartDate DATE NULL,
    EndDate DATE NULL,
    GeoLocation VARCHAR(255) NULL,
    UploadTimestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- Timestamp for ad upload
    LastEditTimestamp TIMESTAMP NULL,  -- Timestamp for last edit
    FOREIGN KEY (UploaderID) REFERENCES Users(UserID),
    FOREIGN KEY (LastEditorID) REFERENCES Users(UserID),
    FOREIGN KEY (BusinessID) REFERENCES Businesses(BusinessID),
    FOREIGN KEY (CategoryID) REFERENCES Categories(CategoryID)
);

-- Updated Users Table (No Changes)
CREATE TABLE Users (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    FirstName VARCHAR(255),
    LastName VARCHAR(255),
    PhoneNumber VARCHAR(20),
    Email VARCHAR(255),
    Role ENUM('Admin', 'Business Owner', 'Individual'),
    DateJoined DATE
);

-- Updated Ad Phone Numbers Table (No Changes)
CREATE TABLE AdPhoneNumbers (
    PhoneID INT AUTO_INCREMENT PRIMARY KEY,
    AdID INT,
    PhoneNumber VARCHAR(20),
    FOREIGN KEY (AdID) REFERENCES Ads(AdID)
);

-- Updated Services Table (No Changes)
CREATE TABLE Services (
    ServiceID INT AUTO_INCREMENT PRIMARY KEY,
    AdID INT,
    ServiceName VARCHAR(255),
    FOREIGN KEY (AdID) REFERENCES Ads(AdID)
);

-- Updated Images Table
CREATE TABLE Images (
    ImageID INT AUTO_INCREMENT PRIMARY KEY,
    FilePath VARCHAR(255),
    AdID INT,
    DateTaken TIMESTAMP NULL,  -- Date and time the image was taken (for vehicle ads)
    GeoData VARCHAR(255) NULL,  -- Embedded location information (latitude/longitude)
    FileType VARCHAR(20) NULL,  -- NEW: File type of the image (e.g., JPEG, PNG)
    FOREIGN KEY (AdID) REFERENCES Ads(AdID)
);
