// muestra FALSA para probar, sin secretos reales
pragma solidity ^0.8.0;
contract Caja {
  function retiro() public {
    (bool ok, ) = msg.sender.call{value: address(this).balance}("");
  }
}
