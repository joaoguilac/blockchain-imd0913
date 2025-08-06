// SPDX-License-Identifier: MIT

// Nome: João Guilherme Lopes Alves da Costa
// Nome: Jonas de Oliveira Freire Filho
// Conta do contrato: https://sepolia.etherscan.io/address/0x6443cb4d56d74b1be0e923e01c63fcb39c37f5fc

pragma solidity ^0.8.19;
import "./token.sol";

contract ICO {
    address public owner;
    JBToken public tokenContract;
    uint256 public tokenPrice;
    uint256 public tokensSold;

    event TokensPurchased(
        address indexed _buyer,
        uint256 _amount,
        uint256 _totalTokensSold
    );

    constructor(JBToken _tokenContract, uint256 _tokenPrice) {
        owner = msg.sender;
        tokenContract = _tokenContract;
        tokenPrice = _tokenPrice;
    }

    function buyTokens(uint256 numberOfTokens) public payable {
        require(
            msg.value == numberOfTokens * tokenPrice,
            "Incorrect amount sent"
        );

        // Transfer tokens to the buyer
        tokenContract.transfer(msg.sender, numberOfTokens);

        // Update tokensSold and emit an event
        tokensSold += numberOfTokens;
        emit TokensPurchased(msg.sender, numberOfTokens, tokensSold);
    }

    function endSale() public {
        require(msg.sender == owner, "Only the owner can end the sale");

        // Transfer remaining tokens back to the owner
        tokenContract.transfer(owner, tokenContract.balanceOf(address(this)));

        // Transfer the Ether balance to the owner
        payable(owner).transfer(address(this).balance);
    }
}
