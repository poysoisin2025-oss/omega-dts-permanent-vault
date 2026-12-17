// SPDX-License-Identifier: MIT
// Copyright © 2026 Nopphadon Thongrueang (นายนพดล ทองเรือง). All Rights Reserved.
pragma solidity ^0.8.20;

contract OmegaDTSPythoniumCore {
    address public immutable owner;
    string public constant COPYRIGHT_HOLDER = "Nopphadon Thongrueang (2026)";
    bytes32 public constant MASTER_MERKLE_ROOT = 0x4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a;

    struct DualTimestampRecord {
        bytes32 payloadHash;
        uint256 t1EdgeTimestamp;
        uint256 t2ChainTimestamp;
        string metadataAnchor;
        bool isVerified;
    }

    mapping(bytes32 => DualTimestampRecord) public registry;
    uint256 public totalAnchoredRecords;

    event DualTimestampAnchored(bytes32 indexed recordId, bytes32 indexed payloadHash, uint256 t1Edge, uint256 t2Chain, string metadataAnchor);

    modifier onlyOwner() {
        require(msg.sender == owner, "Unauthorized: Only Nopphadon Thongrueang");
        _;
    }

    constructor() { owner = msg.sender; }

    function anchorDualTimestamp(bytes32 _payloadHash, uint256 _t1EdgeTimestamp, string calldata _metadataAnchor) external onlyOwner returns (bytes32 recordId) {
        require(_payloadHash != bytes32(0), "Invalid payload hash");
        require(_t1EdgeTimestamp <= block.timestamp + 300, "Time-Drift Violation");
        recordId = keccak256(abi.encodePacked(_payloadHash, _t1EdgeTimestamp, block.timestamp, msg.sender));
        require(!registry[recordId].isVerified, "Record already anchored");

        registry[recordId] = DualTimestampRecord(_payloadHash, _t1EdgeTimestamp, block.timestamp, _metadataAnchor, true);
        totalAnchoredRecords++;
        emit DualTimestampAnchored(recordId, _payloadHash, _t1EdgeTimestamp, block.timestamp, _metadataAnchor);
    }
}
