import unittest

from irc_app.RobotProgram.Command.SetDigitalOutput import SetDigitalOutput
from irc_app.rpc import robotcontrolapp_pb2


class CommandSetDigitalOutputTest(unittest.TestCase):
    def testConstructor(self):
        cmd = SetDigitalOutput()
        self.assertEqual(0, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertTrue(cmd.GetCmdParameters().HasField("set_digital_out"))
        self.assertEqual(0, cmd.GetCmdParameters().set_digital_out.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_digital_out.target_state)

    def testSetState(self):
        cmd = SetDigitalOutput()

        cmd.SetState(True)
        self.assertEqual(0, cmd.GetID())
        self.assertTrue(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_digital_out.output_number)
        self.assertTrue(cmd.GetCmdParameters().set_digital_out.target_state)

        cmd.SetState(False)
        self.assertEqual(0, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_digital_out.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_digital_out.target_state)

        cmd.SetState(True)
        self.assertEqual(0, cmd.GetID())
        self.assertTrue(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_digital_out.output_number)
        self.assertTrue(cmd.GetCmdParameters().set_digital_out.target_state)

    def testSetID(self):
        cmd = SetDigitalOutput()

        try:
            cmd.SetID(-1)
            self.fail()
        except ValueError:
            pass
        self.assertEqual(0, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_digital_out.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_digital_out.target_state)

        cmd.SetID(0)
        self.assertEqual(0, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(0, cmd.GetCmdParameters().set_digital_out.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_digital_out.target_state)

        cmd.SetID(63)
        self.assertEqual(63, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(63, cmd.GetCmdParameters().set_digital_out.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_digital_out.target_state)

        try:
            cmd.SetID(64)
            self.fail()
        except ValueError:
            pass
        self.assertEqual(63, cmd.GetID())
        self.assertFalse(cmd.GetState())
        self.assertEqual(63, cmd.GetCmdParameters().set_digital_out.output_number)
        self.assertFalse(cmd.GetCmdParameters().set_digital_out.target_state)
