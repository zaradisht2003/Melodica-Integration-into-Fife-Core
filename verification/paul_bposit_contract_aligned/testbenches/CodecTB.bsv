import ClientServer::*;
import GetPut::*;
import RegFile::*;
import Extracter::*;
import Normalizer::*;
import Posit_User_Types::*;

module mkCodecTB(Empty);
   Server#(Posit, Posit_Extract) decoder <- mkExtracter(0);
   Server#(Prenorm_Posit, Norm_Posit) encoder <- mkNormalizer(0);
   Server#(Prenorm_Posit, Norm_Posit) roundtrip <- mkNormalizer(0);
   Reg#(Bit#(19)) checked <- mkReg(0);
   RegFile#(Bit#(19), Bit#(32)) decodeInputs <- mkRegFileLoad("decode.hex", 0, 524287);
   RegFile#(Bit#(12), Bit#(42)) encodeInputs <- mkRegFileLoad("encode.hex", 0, 4095);
   Reg#(Bit#(19)) sent <- mkReg(0);
   Reg#(Bit#(19)) received <- mkReg(0);
   Reg#(Bit#(12)) encSent <- mkReg(0);
   Reg#(Bit#(12)) encReceived <- mkReg(0);
   Reg#(Bit#(32)) cycles <- mkReg(0);
   rule tick;
      cycles <= cycles + 1;
      if (cycles > 2000000) $finish(1);
   endrule
   rule sendDecode (sent < fromInteger(`DECODE_COUNT));
      decoder.request.put(decodeInputs.sub(sent));
      sent <= sent + 1;
   endrule
   rule receiveDecode;
      let d <- decoder.response.get;
      roundtrip.request.put(Prenorm_Posit {sign:d.sign, zi:d.ziflag, nan:False, scale:pack(signExtend(d.scale)), frac:d.frac, frac_msb:0, frac_zero:1});
      $display("D %0d %08x %0d %0d %0d %0d", received, decodeInputs.sub(received),
               d.sign, d.scale, d.frac, pack(d.ziflag));
      received <= received + 1;
   endrule
   rule sendEncode (encSent < fromInteger(`ENCODE_COUNT));
      let x = encodeInputs.sub(encSent);
      encoder.request.put(Prenorm_Posit {sign: x[41], zi: unpack(x[40:39]), nan: False,
         scale: truncate(x[38:29]), frac: x[28:2], frac_msb: x[1], frac_zero: x[0]});
      encSent <= encSent + 1;
   endrule
   rule receiveEncode;
      let e <- encoder.response.get;
      $display("E %0d %08x %0d %0d %0d", encReceived, e.posit, pack(e.zi), e.nan, e.rounding);
      encReceived <= encReceived + 1;
   endrule
   rule checkRoundtrip;
      let e <- roundtrip.response.get;
      if (e.posit != decodeInputs.sub(checked)) begin
         $display("ROUNDTRIP FAIL %08x %08x", decodeInputs.sub(checked), e.posit);
         $finish(1);
      end
      checked <= checked + 1;
   endrule
   rule finish (checked == fromInteger(`DECODE_COUNT) && received == fromInteger(`DECODE_COUNT) && encReceived == fromInteger(`ENCODE_COUNT));
      $display("DONE");
      $finish(0);
   endrule
endmodule
