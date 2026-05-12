// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract LogisticsDataStorage {
    // To avoid "Stack too deep" error, tailored to the CSV columns and separated into two groups
    // Group 1: General identifiers and route info
    struct BasicInfo {
        string timestamp;
        string vehicleId;
        string driverId;
        string route;
        string status;
        string vehicleType;
        string deliveryPriority;
    }

    // Group 2: Telemetry and environment data
    struct TechnicalDetails {
        uint256 distanceKm;
        uint256 speedKmh;
        string fuelPercent;
        string fuelConsumptionRate;
        uint256 etaMinutes;
        string trafficCondition;
        string weather;
        string delayRisk;
        string maintenanceStatus;
        uint256 batteryHealth;
        string latitude;
        string longitude;
    }

    struct VehicleRecord {
        BasicInfo basic;
        TechnicalDetails tech;
    }

    // To prevent the contract from growing too large
    uint256 public constant MAX_ENTRIES = 5000;

    // Dynamic array for each CSV row
    VehicleRecord[] public records;

    // Stores the wallet address of the person who deployed the contract
    address public owner;

    // Updated event to track logistics updates
    event RecordAdded(string vehicleId, string status, uint256 time);

    // Reusable security guard
    modifier onlyOwner() {
        require(msg.sender == owner, "Not authorized");
        _;
    }

    // Sets the owner variable to whoever deployed it
    constructor() {
        owner = msg.sender;
    }

    // Function only sees two parameters (the two structs) to pass
    function addRecord(BasicInfo memory _basic, TechnicalDetails memory _tech) public onlyOwner {
        require(records.length < MAX_ENTRIES, "Storage limit reached");
        
        records.push(VehicleRecord(_basic, _tech)); // Adds the new data entry to the end of our "database" array

        emit RecordAdded(_basic.vehicleId, _basic.status, block.timestamp);
    }

    // Getter functions for reading data
    function getTotalRecords() public view returns (uint256) {
        return records.length;
    }

    function getRecord(uint256 index) public view returns (VehicleRecord memory) {
        require(index < records.length, "Index out of bounds");
        return records[index];
    }
}