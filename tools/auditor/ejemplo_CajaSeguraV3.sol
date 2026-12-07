// CajaSeguraV3.sol - CORREGIDO v3
// SPDX-License-Identifier: MIT
pragma solidity 0.8.20;

// OpenZeppelin 5.x - si usas 4.x, cambia a: "@openzeppelin/contracts/access/Ownable.sol" sin argumento
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract CajaSeguraV3 is ReentrancyGuard, Ownable {
    mapping(address => uint256) public pending;
    uint256 public totalPending; // cuanto debemos a usuarios
    bool public pausado;

    // OJO: owner DEBE ser el TimelockController 48h, no tu wallet personal
    // Deploy: 1. Deploy Timelock 48h + Multisig 2-de-3
    //         2. Deploy CajaSeguraV3 con owner = address(timelock)
    constructor(address timelockOwner) Ownable(timelockOwner) {}

    function depositar() external payable {
        require(!pausado, "PAUSADO");
        require(msg.value > 0, "SIN_MONTO");
        pending[msg.sender] += msg.value;
        totalPending += msg.value;
    }

    function retirar() external nonReentrant {
        require(!pausado, "PAUSADO");
        uint256 monto = pending[msg.sender];
        require(monto > 0, "SIN_SALDO");
        pending[msg.sender] = 0;
        totalPending -= monto;
        (bool ok, ) = payable(msg.sender).call{value: monto}("");
        require(ok, "CALL_FAIL");
    }

    // EMERGENCIA CORREGIDA: solo mueve EXCEDENTE, nunca lo que debes a usuarios
    // excedente = balance - totalPending
    function retiroEmergenciaExcedente(address destino) external onlyOwner nonReentrant {
        require(destino != address(0), "DESTINO_CERO");
        uint256 balance = address(this).balance;
        require(balance > totalPending, "SIN_EXCEDENTE");
        uint256 excedente = balance - totalPending;
        (bool ok, ) = payable(destino).call{value: excedente}("");
        require(ok, "CALL_FAIL");
    }

    // Si de verdad hay que vaciar TODO, hay que pausar y reconciliar primero
    function pausar() external onlyOwner {
        pausado = true;
    }
    function despausar() external onlyOwner {
        pausado = false;
    }
}
