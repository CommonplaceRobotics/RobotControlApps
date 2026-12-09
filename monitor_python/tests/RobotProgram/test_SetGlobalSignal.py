import unittest

from irc_app.RobotProgram.Command.SetGlobalSignal import SetGlobalSignal
from irc_app.rpc import robotcontrolapp_pb2


class CommandSetGlobalSignalTest(unittest.TestCase):
    def testConstructor(self):
        cmd = SetGlobalSignal()
        self.assertEqual(0, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertTrue(cmd.GetCmdParameters().HasField("set_global_signal"))
        self.assertEqual(0, cmd.GetCmdParameters().set_global_signal.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_global_signal.target_state)

    def testSetState(self):
        cmd = SetGlobalSignal()

        cmd.SetState(True)
        self.assertEqual(0, cmd.GetID())
        self.assertTrue(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_global_signal.output_number)
        self.assertTrue(cmd.GetCmdParameters().set_global_signal.target_state)

        cmd.SetState(False)
        self.assertEqual(0, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_global_signal.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_global_signal.target_state)

        cmd.SetState(True)
        self.assertEqual(0, cmd.GetID())
        self.assertTrue(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_global_signal.output_number)
        self.assertTrue(cmd.GetCmdParameters().set_global_signal.target_state)

    def testSetID(self):
        cmd = SetGlobalSignal()

        try:
            cmd.SetID(-1)
            self.fail()
        except ValueError:
            pass
        self.assertEqual(0, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_global_signal.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_global_signal.target_state)

        cmd.SetID(0)
        self.assertEqual(0, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_global_signal.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_global_signal.target_state)

        cmd.SetID(99)
        self.assertEqual(99, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(99, cmd.GetCmdParameters().set_global_signal.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_global_signal.target_state)

        try:
            cmd.SetID(100)
            self.fail()
        except ValueError:
            pass
        self.assertEqual(99, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(99, cmd.GetCmdParameters().set_global_signal.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_global_signal.target_state)
