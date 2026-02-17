
%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       26/11/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.2                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Esse script esta embarcado no bloco de "function" do diagrama de blocos em simulink do
% controlador SMC para malha fechada, tanto em parametros nominais e modificados. 
% A função recebe os parametros vindo dos outros blocos e processa o modelo da função de
% deslizamento (integral) e também o sinal de saida do controlador como um todo.
%------------------------------------------------------------------------------------------------


function u = fcn(ref, y, dy, int_e, lambda, K, phi, Ki)
   %Cálculo dos Erros:
   e = ref - y; % Erro atual
   de = 0 - dy; % Derivada do erro
  
   %Superfície de Deslizamento Integral:
   S = de + lambda * e + Ki * int_e;
  
   %Lei de Controle Suave com (Sat):
   %Evita divisão por zero se phi for muito pequeno:
   if phi < 1e-6
       phi = 1e-6;
   end

    %Saturation function: substitui o sign(S) para evitar chattering:
   if S/phi > 1
       sat_S = 1;
   elseif S/phi < -1
       sat_S = -1;
   else
       sat_S = S/phi;
   end
  
   %Saída de Controle:
   u = K * sat_S;
end
