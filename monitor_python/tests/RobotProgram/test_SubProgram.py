import unittest

from irc_app.RobotProgram.Command.SubProgram import SubProgram
from irc_app.rpc import robotcontrolapp_pb2


class CommandSubprogramTest(unittest.TestCase):
    def testConstructor(self):
        cmd = SubProgram()
        self.assertEqual("", cmd.GetProgram())
        self.assertTrue(cmd.GetCmdParameters().HasField("subprogram"))
        self.assertEqual("", cmd.GetCmdParameters().subprogram.program_name)

    def testSetProgram(self):
        cmd = SubProgram()

        prog1 = "Foo"
        prog2 = "Bar"
        prog3 = ""

        cmd.SetProgram(prog1)
        self.assertEqual(prog1, cmd.GetProgram())
        self.assertEqual(prog1, cmd.GetCmdParameters().subprogram.program_name)

        cmd.SetProgram(prog2)
        self.assertEqual(prog2, cmd.GetProgram())
        self.assertEqual(prog2, cmd.GetCmdParameters().subprogram.program_name)

        cmd.SetProgram(prog3)
        self.assertEqual(prog3, cmd.GetProgram())
        self.assertEqual(prog3, cmd.GetCmdParameters().subprogram.program_name)
