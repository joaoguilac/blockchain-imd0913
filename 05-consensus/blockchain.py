'''Classe que implementa um blockchain e disponibiliza alguns endpoints'''
import hashlib
import json
import copy
import time
import socket
from flask import Flask, request
import bitcoinlib
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DIFFICULTY = 4  # Quantidade de zeros (em hex) iniciais no hash valido.


class Blockchain(object):
    '''Classe utilizada para representar um blockchain privado baseado no protocolo Bitcoin.'''

    def __init__(self):
        self.chain = []
        self.mem_pool = []
        self.nodes = set()  # Conjunto para armazenar os nós registrados.
        self.create_genesis_block()

    def create_genesis_block(self):
        '''Cria, minera e retorna o bloco gênesis do blockchain. Chamado somente no construtor.'''
        genesis_block = self.create_block()
        self.mine_proof_of_work(self.prev_block)
        return genesis_block

    def create_block(self):
        '''Cria um novo bloco, inclui todas as transações pendentes e adiciona ao chain.
        O bloco ainda não tem nonce válido.'''
        block = {
            'index': len(self.chain),
            'timestamp': int(time.time()),
            'transactions': self.mem_pool,
            'merkleRoot': self.generate_merkle_root(self.mem_pool),
            'nonce': 0,
            'previousHash': self.get_block_id(self.chain[-1]) if self.chain else '0'*64
        }
        self.mem_pool = []
        self.chain.append(block)
        return block

    def mine_proof_of_work(self, block):
        '''Retorna um nonce válido para o bloco passado como argumento.'''
        nonce = 0
        while self.is_valid_proof(block, nonce) is False:
            nonce += 1
        return nonce

    def register_nodes(self, address):
        '''Adiciona um novo nó ao conjunto de nós registrados.'''
        self.nodes.add(address)
        return json.dumps({'nodes': list(self.nodes)}, indent=4)

    @staticmethod
    def is_valid_transactions(transactions):
        for transaction in transactions:
            tx_copy = copy.copy(transaction)
            tx_copy.pop("signature", None)
            byteTransaction = json.dumps(tx_copy, sort_keys=True).encode()
            valid = Blockchain.verify_signature(transaction['sender'], transaction['signature'], byteTransaction)
            if not valid:
                return False

        return True
    
    def is_valid_chain(self, chain_to_verify):
        ''' Dado uma chain passada como parâmetro, faz toda a verificação
            no blockchain se cada uma dos blocos é válido:
         1. PoW válido
         2. Transações assinadas e válidas
         3. Merkle Root válido
         4. Hash do bloco anterior válido.
        Retorna True se válido, False caso contrário.'''

        prev_block = chain_to_verify[0]
        for block in chain_to_verify[1:]:
            if not Blockchain.is_valid_proof(block, block['nonce']):
                print('invalid proof')
                return False

            if not Blockchain.is_valid_transactions(block['transactions']):
                print('invalid transactions')
                return False

            if block['merkleRoot'] != Blockchain.generate_merkle_root(block['transactions']):
                print('invalid merkleRoot')
                return False

            if block['previousHash'] != Blockchain.get_block_id(prev_block):
                print('invalid previousHash')
                return False

            prev_block = block

        return True

    def resolve_conflicts(self):
        ''' Consulta todos os nós registrados, e verifica se algum outro nó tem um
        blockchain mais comprido e válido. Em caso positivo, substitui seu próprio chain '''

        session = requests.Session()
        retry = Retry(connect=3, backoff_factor=0.5)
        adapter = HTTPAdapter(max_retries=retry)
        session.mount('http://', adapter)

        for node in self.nodes:
            response = session.get(f'{node}/chain')
            if response.status_code == 200:
                chain = response.json()['chain']
                print(chain)
                print(self.is_valid_chain(chain))
                print(len(chain) > len(self.chain))
                if self.is_valid_chain(chain) and len(chain) > len(self.chain):
                    print('entrou')
                    self.chain = chain

    @staticmethod
    def is_valid_proof(block, nonce):
        '''Retorna `True` caso o nonce passado como argumento seja válido
        para o block passado como argumento, `False` caso contrário.'''
        block['nonce'] = nonce
        return Blockchain.get_block_id(block)[:DIFFICULTY] == '0' * DIFFICULTY

    def create_transaction(self, transaction):
        '''Cria, insere no mempool e retorna uma nova transação,
        assinada pela chave privada WIF do remetente.'''

        tx = {
            'sender': transaction['sender'],
            'recipient': transaction['recipient'],
            'amount': transaction['amount'],
            'timestamp': transaction['timestamp']
        }

        tx['signature'] = Blockchain.sign(
            transaction['priv_wif_key'], json.dumps(tx, sort_keys=True))
        self.mem_pool.append(tx)

        return tx

    @staticmethod
    def generate_merkle_root(transactions):
        '''Retorna a Merkle Root de um conjunto de transações.'''
        if len(transactions) == 0:
            return '0'*64

        tx_hashes = []
        for tx in transactions:
            tx_hashes.append(Blockchain.generate_hash(tx))

        return Blockchain._hash_tx_hashes(tx_hashes)

    @staticmethod
    def _hash_tx_hashes(tx_hashes):
        ''' Função auxiliar recursiva para cálculo do MerkleRoot.'''
        if len(tx_hashes) == 1:  # Condição de parada.
            return tx_hashes[0]

        if len(tx_hashes) % 2 != 0:  # Confere se a quantidade de hashes é par.
            # Se não for, duplica o último hash.
            tx_hashes.append(tx_hashes[-1])

        new_tx_hashes = []
        for i in range(0, len(tx_hashes), 2):
            new_tx_hashes.append(Blockchain.generate_hash(
                tx_hashes[i] + tx_hashes[i+1]))

        return Blockchain._hash_tx_hashes(new_tx_hashes)

    @staticmethod
    def generate_hash(data):
        '''Retorna a hash SHA256 dos dados passados como argumento.'''
        blk_serial = json.dumps(data, sort_keys=True).encode()
        return hashlib.sha256(blk_serial).hexdigest()

    @staticmethod
    def get_block_id(block):
        '''Retorna o ID do bloco passado como argumento.
        O ID de um bloco é o hash do seu cabeçalho.'''
        block_copy = copy.copy(block)
        block_copy.pop("transactions", None)
        return Blockchain.generate_hash(block_copy)

    @property
    def prev_block(self):
        '''Retorna o último bloco da chain.'''
        return self.chain[-1]

    @staticmethod
    def get_wif_compressed_private_key(private_key=None):
        '''Retorna a chave privada no formato WIF-compressed da chave privada hex.'''
        if private_key is None:
            private_key = bitcoinlib.random_key()
        return bitcoinlib.encode_privkey(
            bitcoinlib.decode_privkey((private_key + '01'), 'hex'), 'wif')

    @staticmethod
    def get_bitcoin_address_from_wif_compressed(wif_pkey):
        '''Retorna o endereço Bitcoin da chave privada WIF-compressed.'''
        return bitcoinlib.pubtoaddr(bitcoinlib.privkey_to_pubkey(wif_pkey))

    @staticmethod
    def sign(wif_compressed_priv_key, message):
        '''Retorna a assinatura digital da mensagem e a respectiva chave privada WIF-compressed.'''
        return bitcoinlib.ecdsa_sign(message, wif_compressed_priv_key)

    @staticmethod
    def verify_signature(address, signature, message):
        '''Verifica se a assinatura é correspondente a mensagem e o endereço BTC.
        Você pode verificar aqui também: https://tools.bitcoin.com/verify-message/'''
        return bitcoinlib.ecdsa_verify(message, signature, address)

    def toJSON(self):
        return json.dumps(
            {'chain': self.chain, 'mem_pool': self.mem_pool, 'nodes': list(self.nodes)}, indent=4)

    def print_chain(self):
        '''Imprime a cadeia de blocos'''
        for block in reversed(self.chain):

            if block['index'] < len(self.chain):
                print(32*' ', 'A', 39*' ')
                print(32*' ', '|', 39*' ')

            print(f" __________________________________________________________________\n| {0:<0} |\
                    \n ------------------------------------------------------------------\
                    \n| Índice:         Timestamp:              Nonce:                   |\n| {1:<16d}{2:<24d}{3:<25d}|\
                    \n|                                                                  |\
                    \n| Merkle Root:                                                     |\n| {4:<0} |\
                    \n|                                                                  |\
                    \n| Transações:                                                      |\n| {5:<16d}                                                 |\
                    \n|                                                                  |\
                    \n| Hash do último bloco:                                            |\n| {6:<0} |\
                    \n ------------------------------------------------------------------".format(
            Blockchain.get_block_id(block),
            block["index"],
            block["timestamp"],
            block["nonce"],
            block["merkleRoot"],
            len(block["transactions"]),
            block["previousHash"],
        )
    )

# Implemente sua API com os end-points indicados no GitHub Classroom.
# Implemente um teste com ao menos 2 nós simultaneos.

app = Flask(__name__)
blockchain = Blockchain()


# Função de teste
@app.route('/hello', methods=['GET'])
def hello():
    '''Função hello word'''
    return json.dumps("Hello World!", indent=4)


@app.route('/transactions/create', methods=['POST'])
def create():
    '''Endpoint para criar uma nova transação'''
    return blockchain.create_transaction(request.get_json())


@app.route('/transactions/mempool', methods=['GET'])
def mempool():
    '''Enpoint para retornar o pool de memória do Blockchain'''
    return blockchain.mem_pool


@app.route('/mine', methods=['GET'])
def mine():
    '''Minera um bloco'''
    blockchain.create_block()
    blockchain.mine_proof_of_work(blockchain.prev_block)
    return "minerado"


@app.route('/chain', methods=['GET'])
def chain():
    '''Retorna o blockchain completo'''
    return blockchain.toJSON()


@app.route('/nodes/register', methods=['POST'])
def register():
    '''Registra um nó'''
    return blockchain.register_nodes(request.get_json()['nodes'])


@app.route('/nodes/resolve', methods=['GET'])
def resolve():
    '''Resolve um nó'''
    blockchain.resolve_conflicts()
    return "Foi feito o resolve!"


def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0


if __name__ == '__main__':
    port_selected = 5000
    while is_port_in_use(port_selected) is True:
        port_selected += 1
    app.run(port=port_selected)