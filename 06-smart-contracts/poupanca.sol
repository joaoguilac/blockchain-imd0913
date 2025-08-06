// SPDX-License-Identifier: MIT

// Nome: João Guilherme Lopes Alves da Costa
// Nome: Jonas de Oliveira Freire Filho
// Conta do contrato: <https://sepolia.etherscan.io/address/0xF5cB9D4Af1844c6F138C773324e7b6738BA2eE40>

pragma solidity ^0.8.19;

contract Poupanca {
    address private owner;

    struct Deposit {
        uint256 amount;
        uint256 unlockTimestamp;
    }

    mapping(address => Deposit) private deposits;

    modifier haveDeposit() {
        require(deposits[msg.sender].amount > 0, "No active deposit");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    // 1. Depositar um valor definindo o tempo (em dias) em que o valor ficará bloqueado.
    function deposit(uint256 durationInDays) public payable {
        require(
            durationInDays >= 1 && durationInDays <= 30,
            "Invalid duration"
        );
        require(
            deposits[msg.sender].amount == 0,
            "You already have an active deposit"
        );

        uint256 unlockTimestamp = block.timestamp + durationInDays * 1 days;

        deposits[msg.sender] = Deposit({
            amount: msg.value,
            unlockTimestamp: unlockTimestamp
        });
    }

    // 2. Consultar o valor depositado pelo remetente da transação.
    function getBalance() public view returns (uint256) {
        return deposits[msg.sender].amount;
    }

    // 3. Consultar o tempo restante para resgatar meu depósito sem multas.
    function getTimeRemaining() public view haveDeposit returns (uint256) {
        uint256 dayInSeconds = 60 * 60 * 24;

        if (block.timestamp < deposits[msg.sender].unlockTimestamp) {
            uint256 startDate = block.timestamp / dayInSeconds;
            uint256 endDate = deposits[msg.sender].unlockTimestamp / dayInSeconds;
            return endDate - startDate;
        } else {
            return 0;
        }
    }

    // 4. Consultar o valor da multa caso queira sacar o valor antes do tempo.
    function getRate() public view haveDeposit returns (uint256) {
        require(
            getTimeRemaining() > 0,
            "Your deposit is available for withdrawal"
        );

        return deposits[msg.sender].amount / 10;
    }

    // 5. Resgatar o valor depositado em sua totalidade.
    function redeemDeposit() public haveDeposit returns (uint256) {
        uint256 balance;
        if (getTimeRemaining() > 0) {
            balance = ( deposits[msg.sender].amount * 9 ) / 10;
        } else {
            balance = getBalance();
        }

        payable(msg.sender).transfer(balance);

        Deposit storage senderDeposit = deposits[msg.sender];
        senderDeposit.amount = 0;

        return balance;
    }

    // 6. transferir a propriedade de um depósito para outro endereço.
    function transferDeposit(address receiver) public haveDeposit {
        Deposit storage receiverDeposit = deposits[receiver];
        Deposit storage senderDeposit = deposits[msg.sender];

        receiverDeposit.amount += getBalance();
        senderDeposit.amount = 0;
    }
}
