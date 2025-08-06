[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-24ddc0f5d75046c5622901739e7c5dd533143b0c8e959d652212380cedb1ea36.svg)](https://classroom.github.com/a/wW1aQhd7)
[![Open in Visual Studio Code](https://classroom.github.com/assets/open-in-vscode-718a45dd9cf7e7f842a935f5ebbe5719a5e09af4491e668f4dbf3b35d5cca122.svg)](https://classroom.github.com/online_ide?assignment_repo_id=12926557&assignment_repo_type=AssignmentRepo)
# Desenvolvimento de Tokens

Usando a IDE [Remix](http://remix.ethereum.org), desenvolva contratos inteligentes:

- Um que implemente um token fungível padrão ERC20.
- Um que implemente um ICO para o token recém criado.

Esses *smart contracts* serão implantados no blockchain de testes do Ethereum conhecido como *Sepolia Test Network*. Para integração com o Remix, lembre-se que é necessário uma carteira (*wallet*) MetaMask instalada em seu navegador. Também é necessário ao menos uma conta na rede Sepolia com saldo positivo. Para obter *ether* nesta rede, utilize qualquer Faucet disponível na Internet.

## Metodologia e Avaliação

O trabalho deve ser realizado **individualmente ou em dupla**. Os contratos desenvolvidos devem estar em seu repositório privado Github Classroom **até a data prevista na atividade**, com todos os arquivos principais contendo no cabeçalho **os nomes dos componentes e o *link* para o *block explorer* [https://sepolia.etherscan.io](https://sepolia.etherscan.io) referente a conta do seu contrato após o *deploy* na rede Sepolia do Ethereum**. Note que talvez você precise realizar o _deploy_ múltiplas vezes, porém, envie o *link* somente daquela versão que você considera a final para submissão. Fique a vontade caso precise de outros contratos auxiliares (para servir como biblioteca, por exemplo).

Veja um exemplo de como ficará o cabeçalho do seu arquivo *.sol*:
```javascript
// Nome: <nome do componente 1>
// Nome: <nome do componente 2>
// Conta do contrato: <link da conta do seu contrato após o deploy>

// Seu contrato começa aqui!
```

## Atividade 8.1: Token ERC20

Implemente um token padrão ERC20 da sua escolha. Todos os parâmetros do token podem ser definidos pelo seu grupo (nome, oferta, símbolo, etc.). É recomendado utilizar a interface e/ou implementação da [@OpenZeppelin](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/9b3710465583284b8c4c5d2245749246bb2e0094/contracts/token/ERC20/ERC20.sol).

Faça o _deploy_ na rede Sepolia.

## Atividade 8.2: ICO do seu token

Vamos abrir um Initial Coin Offerinf (ICO) do token que você acabou de criar. A ideia é ter um contrato que permita outras contas de obterem seus tokens a partir de ether. Proponha um valor de ether para seu token e permita que seu contrato inteligente que implementa o ICO aprove a transferência de tokens do dono original do token para quem contribuiu no ICO. A imagem abaixa ilustra o fluxo desejado para a transferência de tokens:

![image](fluxo.jpg)

Note que será necessário que os contratos interajam entre si. 


