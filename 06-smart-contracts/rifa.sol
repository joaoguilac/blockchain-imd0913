// SPDX-License-Identifier: MIT

// Nome: João Guilherme Lopes Alves da Costa
// Nome: Jonas de Oliveira Freire Filho
// Conta do contrato: <https://sepolia.etherscan.io/address/0x7541b7fE379DC1E133138d8da6A0681942b7AA6A>

pragma solidity ^0.8.19;

contract Rifa {

    event EntryPurchased(address indexed player, uint256 numberOfEntries);
    event WinnerPicked(address indexed winner, uint256 prize);

    uint public balance;
    uint public rifasNumber;
    address[] public players;

    address private manager;
    uint private managerProfit;

    mapping(address => uint256) private winners;
    mapping(address => uint256) private amountOfEntriesPerPlayer;

    uint private constant RIFA_VALUE = 1000000000000000;

    modifier restricted() {
        require(
            msg.sender == manager,
            "Only the manager can call this function"
        );
        _;
    }

    constructor() {
        manager = msg.sender;
    }

    function random() private view returns (uint256) {
        return
            uint(keccak256(abi.encodePacked(block.timestamp, msg.sender))) % 100;
    }

    function etherToWei(uint etherAmount) private pure returns (uint) {
        return etherAmount * 1e18;
    }

    function clearEntriesMapping() private {
        for (uint i = 0; i < players.length; i++) {
            amountOfEntriesPerPlayer[players[i]] = 0;
        }
    }

    // 1. Função para comprar quantas rifas quiser
    function purshaseEntries() public payable {
        require(msg.value >= RIFA_VALUE, "Minimum contribution is 0.001 ether");

        // Update the balance
        uint fifty_percent = msg.value / 2;
        balance += fifty_percent;
        managerProfit += msg.value - fifty_percent;

        // Calculate the number of entries by dividing the sent Ether by 0.001.
        uint amount = msg.value / RIFA_VALUE;
        rifasNumber += amount;

        // Add the participant's entries.
        amountOfEntriesPerPlayer[msg.sender] += amount;
        for (uint i = 0; i < amount; i++) {
            players.push(msg.sender);
        }

        // Emit an event to notify the purchase.
        emit EntryPurchased(msg.sender, amount);
    }

    // 2. Função para retornar o prêmio atual (em wei)
    // Já tem o get implícito da variável balance

    // 3. Função para retornar o total de rifas compradas pela conta que gerou a transação para esta função.
    function getMyEntries() public view returns (uint256) {
        require(amountOfEntriesPerPlayer[msg.sender] > 0, "No entries found");
        return amountOfEntriesPerPlayer[msg.sender];
    }

    // 4. Função para sortear a rifa
    function pickWinner() public restricted returns (uint256) {
        require(players.length > 0, "No players in the raffle");

        // Pick a random winner
        uint256 winnerIndex = random() % players.length;
        address winnerAddress = players[winnerIndex];

        // Save the winner and prize in the winners map
        uint256 winnerPrize = balance;
        winners[winnerAddress] += winnerPrize;

        // Reset variables
        clearEntriesMapping();
        players = new address[](0);
        balance = 0;

        // Emit an event to notify the winner.
        emit WinnerPicked(winnerAddress, winnerPrize);

        return winnerPrize;
    }

    // 5. Função para sacar tod0 o prêmio
    function claimPrize() public returns (uint256) {
        require(winners[msg.sender] > 0, "No prize to claim");

        // Transfer the prize to the winner
        uint256 prizeToTransfer = winners[msg.sender];
        payable(msg.sender).transfer(prizeToTransfer);
        winners[msg.sender] = 0;

        return prizeToTransfer;
    }

    // Função para sacar o lucro do manager e destruir o contrato
    function getManagerProfitAndDestructContract() public restricted {
        // Transfer any remaining funds in the contract to the manager
        if (managerProfit > 0) {
            payable(manager).transfer(managerProfit);
        }

        // Self-destruct the contract and transfer any remaining ether to the manager
        selfdestruct(payable(manager));
    }
}