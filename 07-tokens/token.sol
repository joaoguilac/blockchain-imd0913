// SPDX-License-Identifier: MIT

// Nome: João Guilherme Lopes Alves da Costa
// Nome: Jonas de Oliveira Freire Filho
// Conta do contrato: https://sepolia.etherscan.io/address/0xfe23308864c8e42cb431d6f62329ce9f7dd0456e

pragma solidity ^0.8.19;
import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract JBToken is ERC20("Jonas Brothers Token", "JB"), Ownable(msg.sender) {
    uint public constant INITIAL_SUPPLY = 1000000;

    constructor() onlyOwner {
        _mint(msg.sender, INITIAL_SUPPLY); // Gerando tokens iniciais.
    }
}
