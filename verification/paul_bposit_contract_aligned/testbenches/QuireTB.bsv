import ClientServer::*;
import FloatingPoint::*;
import GetPut::*;
import PositCore::*;
import RegFile::*;

module mkQuireTB(Empty);
   PositCore_IFC core <- mkPositCore;
   RegFile#(Bit#(8), Bit#(66)) ops <- mkRegFileLoad("quire.hex", 0, 255);
   Reg#(Bit#(8)) cursor <- mkReg(0);
   Reg#(Bit#(8)) result <- mkReg(0);
   Reg#(Bool) reading <- mkReg(False);
   Reg#(Bit#(32)) cycles <- mkReg(0);

   rule timeout;
      cycles <= cycles + 1;
      if (cycles == 20000) $finish(1);
   endrule

   rule issue (!reading && cursor < fromInteger(`OP_COUNT));
      let x = ops.sub(cursor);
      PositCmds command = FMA_P;
      case (x[65:64])
         0: command = FCVT_R_P;
         1: command = FMA_P;
         2: command = FCVT_P_R;
      endcase
      core.server_core.request.put(tuple4(tagged P x[63:32],
                                         tagged P x[31:0], Rnd_Nearest_Even, command));
      cursor <= cursor + 1;
      reading <= command == FCVT_P_R;
   endrule

   rule receive (reading);
      let response <- core.server_core.response.get;
      match {.value, .flags} = response;
      $display("Q %0d %08x %0d", result, value.P, flags.invalid_op);
      result <= result + 1;
      reading <= False;
   endrule

   rule finish (cursor == fromInteger(`OP_COUNT) && !reading);
      $display("DONE");
      $finish(0);
   endrule
endmodule
