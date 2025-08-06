import hashlib, json, time

class Blockchain(object):

    def __init__(self):
        self.chain = []
        self.memPool = []
        self.createGenesisBlock()

    def createGenesisBlock(self):
        # Implemente aqui o método para gerar o bloco Genesis, invocado no construtor da classe,
        # chamando o método createBlock() previamente implementado.
        # O índice do bloco gênesis deve ser 0 (zero), e o previousBlock dele ser 0x0, com 64 dígitos 
        # hexadecimais (256 bits), codificados como uma string.
        # O método deve retornar o bloco genesis criado.
        genesis_block = self.createBlock()
        return genesis_block

    def createBlock(self):
        # Implemente aqui o método para retornar um bloco (formato de dicionário).
        # Lembre que o hash do bloco anterior é o hash na verdade somente do CABEÇALHO do bloco anterior.
        # Inclua o bloco criado na lista `chain`, por enquanto não precisamos valida-lo.
        # O método deve retornar o bloco recém-criado.
        index_block = len(self.chain)
        if (index_block > 0):
            previousHash = self.getBlockID(self.chain[-1])
        else:
            previousHash = 64*"0"

        block = {
            'index': len(self.chain),
            'timestamp': time.time(),
            'nonce': 0,
            'merkleRoot': 64*"0",
            'previousHash': previousHash,
            'transactions': [] # Por enquanto usar lista vazia. 
        }

        self.chain.append(block)

        return block

    @staticmethod
    def getBlockID(block):
        # Implemente aqui um método auxiliar para gerar o ID de um bloco passado como parâmetro.
        # Lembra o que é o ID de um bloco?!?! Hash do seu cabeçalho! 
        # Dica: as transações de um bloco não fazem parte de seu cabeçalho...
        # Dica2: não deixe de usar seus método previamente implementados.

        block_to_hash = {
            'index': block['index'],
            'timestamp': block['timestamp'],
            'nonce': block['nonce'],
            'merkleRoot': block['merkleRoot'],
            'previousHash': block['previousHash'],
        }

        block_id = Blockchain.generateHash(block_to_hash)
        return block_id

    @staticmethod
    def generateHash(data):
        blkSerial = json.dumps(data, sort_keys=True).encode()
        return hashlib.sha256(blkSerial).hexdigest()

    def printChain(self):
        # Implemente aqui um método para imprimir de maneira verbosa e intuitiva o blockchain atual.
        chain_size = len(self.chain)
        init_index = chain_size
        if (chain_size > 0):
            init_index -= 1
        
        for i in range(init_index, -1, -1):
            block = self.chain[i]
            print(' __________________________________________________________________	')
            print(f'| {Blockchain.getBlockID(block)} |')
            print(' ------------------------------------------------------------------ ')
            print('| Índice:         Timestamp:              Nonce:                   |')
            print(f"| {block['index']}               {block['timestamp']}      {block['nonce']}                        |")
            print('|                                                                  |')
            print('| Merkle Root:                                                     |')
            print(f"| {block['merkleRoot']} |")
            print('|                                                                  |')
            print('| Transações:                                                      |')
            print(f"| {len(block['transactions'])}                                                                |")
            print('|                                                                  |')
            print('| Hash do último bloco:                                            |')
            print(f"| {block['previousHash']} |")
            print(' ------------------------------------------------------------------ ')
            if (i != 0):
                print('                                A                                   ')
                print('                                |                                   ')
        # print(json.dumps(self.chain, indent = 4))
        pass

# Teste, fique a vontade para modificar.
blockchain = Blockchain()
for x in range(0, 3): 
    blockchain.createBlock()
blockchain.printChain()
