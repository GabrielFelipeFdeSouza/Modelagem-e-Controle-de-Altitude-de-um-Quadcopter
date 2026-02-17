%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       30/11/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.1                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Este script realiza o pré-processamento do sinal u(t) para geração do espectrograma,
% incluindo corte de amostras, remoção de tempos duplicados, reamostragem para passo
% uniforme e visualização com e sem componente DC. O objetivo é facilitar a análise
% de frequência do sinal do controlador.
%------------------------------------------------------------------------------------------------


%------------------------------------------------------------------------------------------------
% Corte dos Dados (remove 5 primeiros e 5 últimos)
%------------------------------------------------------------------------------------------------
t_cut = t(6:end-5);
u_cut = u(6:end-5);


%------------------------------------------------------------------------------------------------
% Tratamento de Tempo Variável e Duplicatas
% O espectrograma exige frequência de amostragem (Fs) fixa, portanto é necessário
% remover duplicatas e gerar um vetor de tempo uniforme para reamostragem.
%------------------------------------------------------------------------------------------------

%Remove tempos duplicados (mantendo o valor mais recente):
[t_unique, unique_idx] = unique(t_cut, 'last');
u_unique = u_cut(unique_idx);

%Cria vetor de tempo uniforme:
Fs_new = 200; % Frequência de amostragem desejada
t_uniform = (min(t_unique):1/Fs_new:max(t_unique));

%Interpola o sinal para o novo grid de tempo:
u_uniform = interp1(t_unique, u_unique, t_uniform, 'linear');


%------------------------------------------------------------------------------------------------
% Plotagem do Espectrograma Original
%------------------------------------------------------------------------------------------------
figure;

window = 256; %Tamanho da janela
noverlap = 220; %Sobreposição
nfft = 512; %Pontos FFT

spectrogram(u_uniform, window, noverlap, nfft, Fs_new, 'yaxis');
title('Espectrograma do Controlador u(t) - SMC');
colormap('jet');
colorbar;


%------------------------------------------------------------------------------------------------
% Remoção da Componente DC e Novo Espectrograma
%------------------------------------------------------------------------------------------------
u_uniform = u_uniform - mean(u_uniform);

figure;
spectrogram(u_uniform, window, noverlap, nfft, Fs_new, 'yaxis');
title('Espectrograma (Componente DC Removida)');
colormap('jet');
colorbar;
